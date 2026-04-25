from langchain.tools import Tool

from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.utilities import WikipediaAPIWrapper

from email_tool import send_email

# 🔎 Search tool
search = DuckDuckGoSearchRun()

search_tool = Tool(
    name="Search",
    func=search.run,
    description="Search the internet for current information"
)

# 📚 Wikipedia tool
wiki = WikipediaAPIWrapper()

wiki_tool = Tool(
    name="Wikipedia",
    func=wiki.run,
    description="Get info from Wikipedia"
)

# 💾 Save tool
def save_to_file(text):
    with open("output.txt", "a", encoding="utf-8") as f:
        f.write(text + "\n")
    return "Saved to file"

save_tool = Tool(
    name="Save",
    func=save_to_file,
    description="Save text to a file"
)

# 📧 Email tool
send_email_tool = Tool(
    name="Send Email",
    func=send_email,
    description="Send email. Format: to|subject|message"
)