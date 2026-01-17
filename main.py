import asyncio
import pandas as pd
import os
from dotenv import load_dotenv

from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.messages import TextMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient

from agents.data_finding_agent import get_data_finding_agent
from agents.ppt_code_generator_agent import get_ppt_code_generator_agent
from agents.ppt_code_reviewer_agent import get_ppt_code_reviewer_agent
from tools.tool import extract_python_code, run_generated_code

load_dotenv()
api_key = os.getenv("GEMINI_API_2")


async def main():
    # Initialize model client
    model_client = OpenAIChatCompletionClient(
        model="gemini-2.5-flash",
        api_key=api_key,
    )

    # Load agents
    data_agent = get_data_finding_agent(model_client)
    code_gen_agent = get_ppt_code_generator_agent(model_client)
    code_review_agent = get_ppt_code_reviewer_agent(model_client)

    # Create group chat
    round_robin_team = RoundRobinGroupChat(
        participants=[data_agent, code_gen_agent, code_review_agent],
        name="excel_to_ppt_automation_team",
        description="A team of agents that collaboratively find data, generate python code, and review python code for Excel automation tasks.",
        termination_condition=TextMentionTermination(text="TERMINATE")
    )

    # Load Excel data
    df = pd.read_excel("data.xlsx")

    query = TextMessage(
        content=f"Take this data in the excel sheet {df} and generate python code to create a PowerPoint presentation summarizing the key insights. Make sure to review the code for accuracy and efficiency before finalizing it.",
        source="user"
    )

    print("🧠 Running Agentic Pipeline...")


    response = await round_robin_team.run(task=query)

    final_output = response.messages[-2].content
    print(final_output)

    print("📝 Extracting Python code...")
    python_code = extract_python_code(final_output)
    print(python_code)

    print("⚙️ Running generated PowerPoint code...")
    run_generated_code(python_code)

    print("✅ Pipeline completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
