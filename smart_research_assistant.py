# ============================================
# 1. Import Modules
# ============================================
import streamlit as st
import wikipedia
import os
from tavily import TavilyClient
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import json
# Load .env file
load_dotenv()

# ============================================
# 2. Page Configuration
# ============================================
st.set_page_config(
    page_title="Wiki Research Assistant",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# 3. Environment Setup
# ============================================
os.environ["LANGCHAIN_TRACING_V2"] = "true"


# ============================================
# 4. Helper Functions (Wikipedia)
# ============================================

def get_wikipedia_summary(name: str, language: str) -> str:
    """Gets a summary from Wikipedia."""
    try:
        # Clean name
        name = name.strip()
        if not name:
            return "Error: No name provided."

        # Set User-Agent (critical for Wikipedia API)
        wikipedia.set_user_agent("WikiResearchAssistant/1.0 (your-email@example.com)")
        wikipedia.set_lang(language)

        search_results = wikipedia.search(name)

        if not search_results:
            return "NOT_FOUND"

        # Exact matching logic
        best_match = None
        for result in search_results:
            if result.lower() == name.lower():
                best_match = result
                break
            elif result.lower().startswith(name.lower()):
                best_match = result
                break

        if not best_match:
            best_match = search_results[0]

        # Try to get page
        try:
            page = wikipedia.page(best_match, auto_suggest=False)
        except Exception as e:
            try:
                page = wikipedia.page(best_match, auto_suggest=True)
            except Exception as e2:
                return f"Error: Could not load page for '{best_match}'. Details: {str(e2)}"

        return f"=== {page.title} ===\n\n{page.summary[:400]}...\n\nLink: {page.url}"

    except json.JSONDecodeError:
        return "Error: Wikipedia API returned invalid JSON (Network issue or blocked request)."
    except Exception as e:
        return f"Error: {str(e)}"


def get_wikipedia_url(name: str, language: str) -> str:
    """Gets the Wikipedia URL for a person."""
    try:
        # Clean name
        name = name.strip()
        if not name:
            return "Error: No name provided."

        # Set User-Agent (critical for Wikipedia API)
        wikipedia.set_user_agent("WikiResearchAssistant/1.0 (your-email@example.com)")
        wikipedia.set_lang(language)

        search_results = wikipedia.search(name)

        if not search_results:
            return "NOT_FOUND"

        # Exact matching logic
        best_match = None
        for result in search_results:
            if result.lower() == name.lower():
                best_match = result
                break
            elif result.lower().startswith(name.lower()):
                best_match = result
                break

        if not best_match:
            best_match = search_results[0]

        # Try to get page
        try:
            page = wikipedia.page(best_match, auto_suggest=False)
        except Exception as e:
            try:
                page = wikipedia.page(best_match, auto_suggest=True)
            except Exception as e2:
                return f"Error: Could not load page for '{best_match}'. Details: {str(e2)}"

        return f"WIKIPEDIA_URL: {page.url}"

    except json.JSONDecodeError:
        return "Error: Wikipedia API returned invalid JSON (Network issue or blocked request)."
    except Exception as e:
        return f"Error: {str(e)}"


# ============================================
# 5. Create Agent Function (Manual Control)
# ============================================

@st.cache_resource
def create_agent(language: str = "en"):
    """Create Agent with manual control (no loop)."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    # --- 1. Define Tool Functions ---

    # Wikipedia Summary
    def get_wikipedia_summary_func(name: str) -> str:
        if not name:
            return "Error: No name provided."
        return get_wikipedia_summary(name, language)

    # Wikipedia URL
    def get_wikipedia_url_func(name: str) -> str:
        if not name:
            return "Error: No name provided."
        result = get_wikipedia_url(name, language)
        return result if result.startswith("WIKIPEDIA_URL:") else f"Error: {result}"

    # Tavily Web Search
    def search_web_func(query: str) -> str:
        """Searches the web for links, news, or specific info."""
        try:
            api_key = os.getenv("TAVILY_API_KEY")
            if not api_key:
                return "Error: TAVILY_API_KEY not found in environment variables."

            tavily = TavilyClient(api_key=api_key)

            # Optimize query for links
            if "link" in query.lower() or "url" in query.lower():
                query = f"{query} official link site:twitter.com OR site:x.com OR site:instagram.com"

            response = tavily.search(query=query, max_results=3, search_depth="basic")

            if not response.get("results"):
                return "No results found."

            output = []
            for i, r in enumerate(response["results"], 1):
                title = r.get("title", "No Title")
                url = r.get("url", "No URL")
                output.append(f"{i}. {title}: {url}")

            return "\n".join(output)
        except Exception as e:
            return f"Search error: {str(e)}"

    # --- 2. Create Tool Objects ---

    summary_tool = Tool(
        name="get_wikipedia_summary",
        func=get_wikipedia_summary_func,
        description=f"Use this when the user asks for biography, life story, or general info about a person. Returns a summary starting with '==='."
    )

    url_tool = Tool(
        name="get_wikipedia_url",
        func=get_wikipedia_url_func,
        description="Use this ONLY when the user specifically asks for the Wikipedia URL of a person."
    )

    search_tool = Tool(
        name="search_web",
        func=search_web_func,
        description="Use this to find social media links (Twitter, Instagram, etc.), latest news, official websites, or any information NOT found on Wikipedia. Use this if the user asks for 'Twitter link', 'Instagram', 'latest news', or 'official website'."
    )

    tools = [url_tool, summary_tool, search_tool]
    valid_tools = {t.name: t for t in tools}

    # --- 3. Chain 1: Decide which tool to use ---

    tool_decision_prompt = PromptTemplate.from_template(
        f"""You are a helpful assistant. You have access to the following tools:
- get_wikipedia_url: Returns ONLY the Wikipedia URL for a person.
- get_wikipedia_summary: Returns a summary starting with '===' for a person.
- search_web: Searches the web for social media links (Twitter, etc.), latest news, official websites, or info NOT on Wikipedia.

Analyze the user's question and decide which tool to use:
- If user asks for "Wikipedia URL" -> Use 'get_wikipedia_url'.
- If user asks for "biography", "tell me about", "life story" -> Use 'get_wikipedia_summary'.
- If user asks for "Twitter link", "Instagram", "latest news", "official website", or anything else -> Use 'search_web'.

Respond ONLY with the tool name (no explanation).

Question: {{input}}
Tool Name:"""
    )

    tool_chain = tool_decision_prompt | llm | StrOutputParser()

    # --- 4. Chain 2: Generate final answer ---

    final_answer_prompt = PromptTemplate.from_template(
        f"""You are a helpful assistant. You have received information from a tool.

Tool Output: {{observation}}

INSTRUCTIONS:
1. Check the Tool Output:
   - IF it starts with "WIKIPEDIA_URL:": Extract the URL and say: "Here is the Wikipedia URL: [URL]".
   - IF it starts with "===" (Summary): Summarize the content briefly and include the link.
   - IF it is a list of links (from search_web): Present the most relevant link clearly (e.g., "Here is the Twitter link: [URL]").
   - IF it starts with "Error:" or "Search error:": Return the error message.
   - IF it is "No results found": Say "I could not find that information."

2. Do NOT make up information. Stick to the Tool Output.
3. Your response must be in {language.upper()} language.

Final Answer:"""
    )

    answer_chain = final_answer_prompt | llm | StrOutputParser()

    # --- 5. Execute function ---

    def run_agent(query: str) -> str:
        try:
            # Step 1: Decide tool
            tool_name = tool_chain.invoke({"input": query}).strip()

            # Validate tool name
            if tool_name not in valid_tools:
                for name in valid_tools:
                    if name in tool_name:
                        tool_name = name
                        break
                else:
                    return f"Error: Could not determine the correct tool. Got: {tool_name}"

            # Step 2: Call tool
            tool = valid_tools[tool_name]

            # Pass different parameters based on tool
            if tool_name == "search_web":
                observation = tool.invoke({"query": query})
            else:
                observation = tool.invoke({"name": query})

            # Step 3: Generate final answer
            final_answer = answer_chain.invoke({"observation": observation})

            return final_answer

        except Exception as e:
            return f"Error: {str(e)}"

    return run_agent


# ============================================
# 6. Main Streamlit UI
# ============================================

def main():
    # Page Title
    st.title("Wiki Research Assistant")
    st.markdown("### Enter a person's name to search Wikipedia information")

    # Sidebar
    with st.sidebar:
        st.header("Settings")

        # Language Selection
        st.subheader("Language Preference")

        language_map = {
            "English": "en",
            "Chinese (繁體中文)": "zh"
        }

        selected_label = st.selectbox(
            "Select Wikipedia and output language:",
            options=list(language_map.keys()),
            index=0,
            help="Choose the language for Wikipedia content and AI responses"
        )

        language = language_map[selected_label]

        # Set Wikipedia language
        wikipedia.set_lang(language)

        st.markdown("---")

        # API Key Instructions
        st.subheader("API Keys Required")
        st.info("Please ensure the following environment variables are set:")
        st.code("""
OPENAI_API_KEY=sk-xxx
LANGCHAIN_API_KEY=lsv2_xxx
LANGCHAIN_TRACING_V2=true
TAVILY_API_KEY=tvy_xxx
        """, language="bash")

        # Clear History Button
        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.rerun()

        st.markdown("---")

        # Example Queries
        st.subheader("Example Queries")

        if language == "en":
            examples = [
                "Tell me about Albert Einstein.",
                "Get me Elon Musk's Wikipedia URL.",
                "Find Elon Musk's Twitter link.",
                "What is the latest news about Tesla?"
            ]
        else:
            examples = [
                "查找 愛因斯坦 的生平資料。",
                "給我 馬斯克 的維基百科網址。",
                "找 馬斯克 的 Twitter 連結。",
                "Tesla 的最新新聞是什麼？"
            ]

        for example in examples:
            if st.button(example):
                st.session_state.query = example
                st.rerun()

        st.markdown("---")

        # About Section
        st.subheader("About")
        st.markdown("""
        This is a **LangChain-powered Wiki Research Assistant** that uses the Wikipedia API and Tavily search to find person information.

        **Features:**
        - Multi-language support (English/Chinese)
        - Automatic tool selection (Wikipedia URL, Summary, Web Search)
        - Social media link search (Twitter, Instagram, etc.)
        - Chat history management
        - Error handling

        **Technology Stack:**
        - LangChain 0.3.0
        - Wikipedia API
        - Tavily Search
        - Streamlit
        - OpenAI GPT
        """)

    # Initialize Session State
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "query" not in st.session_state:
        st.session_state.query = ""

    # Display Chat History
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User Input
    if query := st.chat_input("Enter a person's name to search..."):
        # Show user message
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        # Show assistant response
        with st.chat_message("assistant"):
            with st.spinner("Searching..."):
                try:
                    agent = create_agent(language)
                    answer = agent(query)

                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})

                except Exception as e:
                    error_msg = f"Error occurred: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

    # Handle Example Button Click
    if st.session_state.query:
        query = st.session_state.query
        st.session_state.query = ""

        # Show user message
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        # Show assistant response
        with st.chat_message("assistant"):
            with st.spinner("Searching..."):
                try:
                    agent = create_agent(language)
                    answer = agent(query)

                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})

                except Exception as e:
                    error_msg = f" Error occurred: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})


# ============================================
# 7. Run Application
# ============================================

if __name__ == "__main__":
    main()