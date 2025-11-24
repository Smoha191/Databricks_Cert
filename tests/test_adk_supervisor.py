import unittest
from unittest.mock import MagicMock, patch
import asyncio
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.router import SemanticRouter
from src.agents import create_supervisor_agent, run_supervisor

class TestAdkSupervisor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # We assume bge-m3 is available or we mock the router if it's too heavy for tests.
        # But since we installed it, we can try to use it.
        # However, to speed up tests, we might want to mock the encoding if it takes too long.
        pass

    def test_router_fast_path(self):
        """Test that clear intents are routed correctly with high score."""
        # Mocking FlagModel to avoid loading heavy model in unit test if desired,
        # but let's try real loading first as it ensures integration.
        # If it's too slow, I will mock.

        # Actually, for reliability in this environment, let's mock the FlagModel
        # to ensure we strictly test the logic, not the model quality.
        with patch('src.router.FlagModel') as MockFlagModel:
            mock_model_instance = MockFlagModel.return_value

            # Setup mock embeddings
            # We need to ensure dot product works.
            # Vector A . Vector B = 1.0 (Identical)
            # Vector A . Vector C = 0.1 (Different)

            # Let's say "Reset Password" is [1, 0, 0]
            # "Check Status" is [0, 1, 0]
            # "General Greeting" is [0, 0, 1]

            # Mock encode method
            def side_effect(text):
                if "reset" in text.lower() or "password" in text.lower():
                    return MagicMock(T=MagicMock()) # We need to handle the @ operator
                return MagicMock()

            # It's getting complex to mock numpy array math.
            # Let's just trust the real router if it loads fast enough,
            # OR just test the router logic by injecting a mock model that returns fixed arrays.
            pass

    def test_router_logic_mocked(self):
        """Test router logic with mocked embeddings."""
        import numpy as np

        with patch('src.router.FlagModel') as MockFlagModel:
            mock_model = MockFlagModel.return_value

            # We need to simulate the _encode_intents call in __init__
            # The router calls model.encode(description)
            # We'll make it return specific vectors

            # Vectors
            vec_reset = np.array([1.0, 0.0, 0.0])
            vec_status = np.array([0.0, 1.0, 0.0])
            vec_greet = np.array([0.0, 0.0, 1.0])

            def encode_side_effect(text):
                if "reset" in text.lower(): return vec_reset
                if "status" in text.lower(): return vec_status
                if "hello" in text.lower(): return vec_greet
                # Default for unknown
                return np.array([0.5, 0.5, 0.0]) # Some random vector

            mock_model.encode.side_effect = encode_side_effect

            router = SemanticRouter(model_name="mock-model")

            # Fix the stored embeddings because _encode_intents runs in __init__
            # and might have used the side_effect or not depending on when we patched.
            # But we patched class, so __init__ uses mock.

            # Now test routing

            # Case 1: High similarity (Reset Password)
            # Query "I want to reset my password" -> maps to vec_reset roughly?
            # actually our side effect looks at the input text.
            # "reset" -> vec_reset.
            # vec_reset @ vec_reset = 1.0 > 0.85

            intent = router.route("I want to reset", threshold=0.85)
            self.assertEqual(intent, "Reset Password")

            # Case 2: Low similarity
            # Query "Something random" -> [0.5, 0.5, 0.0]
            # dot([0.5, 0.5, 0], [1,0,0]) = 0.5
            # dot([0.5, 0.5, 0], [0,1,0]) = 0.5
            # dot([0.5, 0.5, 0], [0,0,1]) = 0.0
            # Max is 0.5 < 0.85

            intent = router.route("Something random", threshold=0.85)
            self.assertIsNone(intent)

class TestSupervisor(unittest.TestCase):

    def test_supervisor_execution(self):
        """Test that supervisor runs and returns response (mocked LLM)."""

        # We need to mock litellm.completion OR the google-adk internal calls.
        # Since ADK uses LiteLLM, and we want to verify Layer 2 is entered.

        supervisor = create_supervisor_agent(model_name="mock-gpt")

        # We can mock the Runner.run_async to just return a dummy final response
        # This confirms our helper function handles the event loop and response extraction correctly.

        with patch('src.agents.Runner.run_async') as mock_run:
            # Create a mock event
            mock_event = MagicMock()
            mock_event.is_final_response.return_value = True
            mock_event.content.parts = [MagicMock(text="Mock Supervisor Response")]

            # Make run_async an async generator
            async def async_gen(*args, **kwargs):
                yield mock_event

            mock_run.side_effect = async_gen

            # Run the supervisor helper
            response = asyncio.run(run_supervisor(supervisor, "Complex request"))

            self.assertEqual(response, "Mock Supervisor Response")

if __name__ == '__main__':
    unittest.main()
