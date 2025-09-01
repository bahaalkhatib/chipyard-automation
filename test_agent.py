import unittest
from unittest.mock import patch, MagicMock
import agent

class TestAgent(unittest.TestCase):
    #OpenAI now refers to whatever was imported at import-time, not openai.OpenAI
    #patch basically creates a mock obpython -m pip show openaiject which will be used instead of the actual api call, and i called it mock_openai
    @patch("agent.OpenAI")
    def test_functionality(self, mock_openai):

        ##API MOCKING

        #return value of calling OpenAI() will be a magic mock instance
        mock_client = MagicMock()
        mock_openai.return_value = mock_client

        #mock the response of client.responses.create
        output = MagicMock()
        output.output_text = """["grep -r WithNBigCores generators/rocket-chip/src/main/scala/",  
            "grep -r RocketConfig generators/chipyard/src/main/scala/",  
            "grep -r AbstractConfig generators/chipyard/src/main/scala/",  
            "grep -r Config generators/chipyard/src/main/scala/",  
            "grep -r UART generators/chipyard/src/main/scala/"]"""
        
        #does not matter if func create takes args or not 
        mock_client.responses.create.return_value = output

        #parse_args can accept a list of strings as args
        result = agent.main(["--number_of_cores", "2", "--tile_type", "rocket", "--simulator_type", "verilator"])
        assert result == 0
