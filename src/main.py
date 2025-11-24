import asyncio
import os
import sys

# Ensure src is in python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.router import SemanticRouter
from src.agents import reset_password_agent, check_status_agent, general_greeting_agent, create_supervisor_agent, run_supervisor

# Mappings for direct execution from router
INTENT_TO_HANDLER = {
    "Reset Password": reset_password_agent,
    "Check Status": check_status_agent,
    "General Greeting": general_greeting_agent
}

async def main():
    print("Initializing ADK Supervisor System...")

    # 1. Initialize Semantic Router (Layer 1)
    try:
        router = SemanticRouter()
    except Exception as e:
        print(f"Failed to load Semantic Router: {e}")
        return

    # 2. Initialize Supervisor (Layer 2)
    # Using 'azure/gpt-4o' as a fallback/default if specific 4.1 isn't standard,
    # but user asked for "azure/gpt-4.1" equivalent.
    # If the user has specific deployment, they should set it or we use what was requested.
    # The requirement said "use azure OpenAi gpt4.1". I will use that string.
    supervisor_model = "azure/gpt-4.1"
    supervisor = create_supervisor_agent(model_name=supervisor_model)

    print("\nSystem Ready. Type 'exit' to quit.\n")

    while True:
        try:
            user_input = input("User: ").strip()
        except EOFError:
            break

        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit"]:
            break

        print("\n[Layer 1] Analyzing Intent...")
        intent = router.route(user_input, threshold=0.85)

        if intent:
            print(f"[Layer 1] Fast Path Triggered! Intent: {intent}")
            handler = INTENT_TO_HANDLER.get(intent)
            if handler:
                response = handler()
                print(f"Agent Response: {response}")
            else:
                print(f"Error: No handler found for intent {intent}")
        else:
            print("[Layer 1] Low confidence. Routing to Layer 2 (Supervisor)...")
            print("[Layer 2] Supervisor Reasoning & Orchestration...")

            try:
                response = await run_supervisor(supervisor, user_input)
                print(f"Supervisor Response: {response}")
            except Exception as e:
                print(f"Supervisor Error: {e}")
                print("Make sure Azure OpenAI environment variables are set correctly (AZURE_API_KEY, AZURE_API_BASE, etc.)")

        print("-" * 50)

if __name__ == "__main__":
    asyncio.run(main())
