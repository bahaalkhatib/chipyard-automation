import argparse
import subprocess
import ast
from openai import OpenAI
from pathlib import Path

def args(argv=None):
    parser = argparse.ArgumentParser(description="Create your own config")
    parser.add_argument("--number_of_cores", type=int, required=True)
    parser.add_argument("--tile_type", choices=["boom", "rocket"], required=True)
    parser.add_argument("--simulator_type", choices=["verilator", "vsc"], required=True)
    args = parser.parse_args(argv)
    return args

def prompt_Chatgpt(prompt):
    client = OpenAI()

    return client.responses.create(
        model="gpt-5-nano",
        input=prompt).output_text

# need for figure out what else the user would like to input
def generate_initial_prompt(tile_type, simulator_type, number_of_cores):
    prompt = """I am using chipyard. I want to build a """  +  tile_type + """ tile based configuration.
    I am using a """ + simulator_type + """ as my simulator, and I would like 
    to run a test on the simulated SoC. I want to write a config with """ + str(number_of_cores) + """ """ + tile_type + """ cores. Before doing so, 
    what grep commands should I run in order to get the correct packages 
    for the parameters you will be using? 
    Give me the grep commands in a format that i can directly input into a subprocess function call. For example, if grep -r 'WithNBigCores' generators/rocket-chip/src/main/scala/ and grep -r 'RocketConfig' generators/chipyard/src/main/scala/ you would want to me run, then give me an list like the following (not in one big list, seperated by commas): ["grep", "-r", "WithNBigCores", "generators/rocket-chip/src/main/scala/"], ["grep", "-r", "RocketConfig", "generators/chipyard/src/main/scala/"]. Please ONLY give grep commands!"""
    return prompt

def fix_error_prompt(config, error):
    prompt = """I ran the config you provided: """ + config + """. I got the following error: """ + error 
    + """. Please fix error and output correct config."""
    return prompt

def main(argv=None):
    user_input = args(argv)

    prompt = generate_initial_prompt(user_input.tile_type, user_input.simulator_type, user_input.number_of_cores)

    commands = prompt_Chatgpt(prompt)
    
    prompt = "I asked you this prompt: " + prompt + ". I ran these grep commands:" + commands + "and got this output: "
    commands = ast.literal_eval(commands)
    # Run grep commands
    for cmd in commands: 
        output = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        prompt = prompt + output.stdout

    prompt = prompt + ". Name the config CustomConfig!"
    config = prompt_Chatgpt(prompt)
    number_of_iterations = 1

    # Write config into .scala file
    path = Path("/chipyard/generators/chipyard/src/main/scala/config/customConfig.scala")
    path.write_text(config, encoding="utf-8")

    # Simulate it -- MAKE SURE THAT CONFIG IS NAMED CustomConfig
    output = subprocess.run(
        ['make', 'CONFIG=CustomConfig'], 
        cwd="/chipyard/sims/" + user_input.simulator_type, 
        capture_output=True, 
        text=True
    )

    while output.returncode != 0:
        prompt = fix_error_prompt(config, output.stderr)
        path.write_text(config, encoding="utf-8")

        output = subprocess.run(
            ['make', 'CONFIG=CustomConfig'], 
            cwd="/chipyard/sims/" + user_input.simulator_type, 
            capture_output=True, 
            text=True
        )
        number_of_iterations += 1

    print(f"Custom config successfully compiled. It took LLM {number_of_iterations} tries.")
    return 0
    
if __name__ == "__main__":
    main()  
