import os
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Mock Agents (Functions)
def reset_password_agent(user_id: str = "unknown") -> str:
    return f"Reset Password Agent: Initiating password reset procedure for user {user_id}."

def check_status_agent(order_id: str = "latest") -> str:
    return f"Check Status Agent: Checking status for order {order_id}... It is currently in transit."

def general_greeting_agent() -> str:
    return "Greeting Agent: Hello! How can I assist you today?"

# Supervisor Agent
def create_supervisor_agent(model_name: str = "azure/gpt-4o"): # Using gpt-4o as default, can be overridden

    # We define the tools/functions the supervisor can call
    # In a real ADK scenario, we might wrap these as Tools.
    # For this simplified CLI, the supervisor might just output text telling us what to do,
    # OR we can give it tools to call.
    # Given the requirements: "It performs reasoning... It generates a plan and orchestrates the agents."

    # Let's define the tools for the supervisor
    def call_reset_password(user_input: str) -> dict:
        """Call this to reset a password."""
        return {"status": "success", "output": reset_password_agent()}

    def call_check_status(user_input: str) -> dict:
        """Call this to check status."""
        return {"status": "success", "output": check_status_agent()}

    # We use LiteLlm wrapper
    # Note: Using 'azure/gpt-4.1' as requested by user, but LiteLLM usually maps this to a deployment name.
    # We will assume the environment variables AZURE_API_KEY, AZURE_API_BASE, AZURE_API_VERSION are set
    # and match the model name provided.

    print(f"Initializing Supervisor with model: {model_name}")

    supervisor = Agent(
        name="supervisor_agent",
        model=LiteLlm(model=model_name),
        description="A supervisor agent that orchestrates other agents.",
        instruction=(
            "You are a sophisticated Supervisor Agent. "
            "Your goal is to handle complex user requests. "
            "You have access to 'reset_password' and 'check_status' tools. "
            "If a request matches one of these simple tasks, use the tool. "
            "If the request is complex (e.g., 'Check status and then reset my password'), "
            "break it down and call the necessary tools in order. "
            "Always provide a final summary to the user."
        ),
        tools=[call_reset_password, call_check_status]
    )
    return supervisor

# Helper to run the supervisor
async def run_supervisor(supervisor: Agent, query: str, session_id: str = "session_1"):
    print(f"Supervisor received query: {query}")

    session_service = InMemorySessionService()
    session = session_service.create_session(
        app_name="adk_app",
        user_id="user_1",
        session_id=session_id
    )

    runner = Runner(
        agent=supervisor,
        app_name="adk_app",
        session_service=session_service
    )

    content = types.Content(role='user', parts=[types.Part(text=query)])

    final_response = ""
    async for event in runner.run_async(
        user_id="user_1",
        session_id=session_id,
        new_message=content
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response = event.content.parts[0].text
            break

    return final_response
