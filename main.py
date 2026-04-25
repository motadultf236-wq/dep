from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.output_parsers import RetryOutputParser
from langchain.agents import create_tool_calling_agent, AgentExecutor

from tools import search_tool, wiki_tool, save_tool

# Load env variables
load_dotenv()

# ---------------------------
# Structured Output Schema
# ---------------------------
class ResearchResponse(BaseModel):
    topic: str
    summary: str
    sources: list[str]
    tools_used: list[str]


# ---------------------------
# LLM (use OpenAI for stability)
# ---------------------------
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# ---------------------------
# Parser (with retry)
# ---------------------------
parser = PydanticOutputParser(pydantic_object=ResearchResponse)
retry_parser = RetryOutputParser.from_llm(parser=parser, llm=llm)

# ---------------------------
# Prompt
# ---------------------------
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are a research assistant.

- Use tools when necessary.
- Provide accurate and concise research.
- ALWAYS return output in this format:
{format_instructions}

- After generating the final answer, save it using the save_text_to_file tool.
""",
        ),
        ("placeholder", "{chat_history}"),
        ("human", "{query}"),
        ("placeholder", "{agent_scratchpad}"),
    ]
).partial(format_instructions=parser.get_format_instructions())

# ---------------------------
# Tools
# ---------------------------
tools = [search_tool, wiki_tool, save_tool]

# ---------------------------
# Agent
# ---------------------------
agent = create_tool_calling_agent(
    llm=llm,
    prompt=prompt,
    tools=tools
)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True
)

# ---------------------------
# Run
# ---------------------------
query = input("What can I help you research? ")

raw_response = agent_executor.invoke({"query": query})

try:
    structured_response = retry_parser.parse(raw_response.get("output"))
    print("\n✅ Structured Output:\n")
    print(structured_response)

except Exception as e:
    print("\n❌ Error parsing response:", e)
    print("\nRaw Response:\n", raw_response)