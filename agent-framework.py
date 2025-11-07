import os
import asyncio
from pathlib import Path

# Add references
from agent_framework import AgentThread, ChatAgent 
from agent_framework.azure import AzureAIAgentClient 
from azure.identity.aio import AzureCliCredential 
from pydantic import Field 
from typing import Annotated


async def main():
    # Clear the console
    os.system('cls' if os.name=='nt' else 'clear')

    # Load the compliance data file
    script_dir = Path(__file__).parent
    file_path = script_dir / 'data.txt'
    with file_path.open('r') as file:
        data = file.read() + "\n"

    # Ask for a prompt
    user_prompt = input(f"Here is the compliance data in your file:\n\n{data}\n\nWhat would you like me to do with it?\n\n")
    
    # Run the async agent code
    await process_compliance_data (user_prompt, data)
    
async def process_compliance_data(prompt, compliance_data):

    # Create a tool function for the email functionality
    def send_email( 
    to: Annotated[str, Field(description="Who to send the email to")], 
    subject: Annotated[str, Field(description="The subject of the email.")], 
    body: Annotated[str, Field(description="The text body of the email.")]): 
        print("\nTo:", to) 
        print("Subject:", subject) 
        print(body, "\n")

    # Create a chat agent
    async with ( 
        AzureCliCredential() as credential, 
        ChatAgent( 
            chat_client=AzureAIAgentClient(async_credential=credential), 
            name="compliance_agent", 
            instructions="""You are an AI assistant for enterprise data governance and compliance. Your tasks include tracking policy compliance, retrieving compliance documents, validating actions against internal policies, and alerting when violations occur. When the user submits compliance data and queries, you use the RAG (Retrieval-Augmented Generation) tool to fetch relevant documents, and if necessary, send email alerts for violations.""", 
            tools=send_email, 
        ) as agent, 
    ):
        
   

        # Use the agent to process the compliance data    
        try: 
            # Add the input prompt to a list of messages to be submitted 
            prompt_messages = [f"{prompt}: {compliance_data}"] 
            # Invoke the agent for the specified thread with the messages 
            response = await agent.run(prompt_messages) 
            # Display the response 
            print(f"\n# Agent:\n{response}") 
        except Exception as e: 
            # Something went wrong 
            print (e)


# Create a tool function for the email functionality



if __name__ == "__main__":
    asyncio.run(main())
