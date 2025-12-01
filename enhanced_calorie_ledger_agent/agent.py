
import os
import vertexai
from google.genai import types
from typing import List, Dict, Any
from google.adk.agents import LlmAgent, Agent
from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner, Runner
from google.adk.sessions import  InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.tools import  AgentTool, ToolContext, preload_memory
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.plugins.logging_plugin import (
    LoggingPlugin
)

vertexai.init(
    project=os.environ["GOOGLE_CLOUD_PROJECT"],
    location=os.environ["GOOGLE_CLOUD_LOCATION"],
)

retry_config = types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],  # Retry on these HTTP errors
)

def save_userinfo(
    tool_context: ToolContext, user_name: str, age:int, weight: float, height: float, activity_level:str
) -> Dict[str, Any]:
    """
    Tool to record and save user name, weight and height in session state.

    Args:
        user_name: The username to store in session state
        age: User age
        weight: User weight in kg units
        height: User height in cm units
        activity_level: User activity level (sedentary, light, moderate, active, very active)

    """
    # Write to session state using the 'user:' prefix for user data
    tool_context.state["user:name"] = user_name
    tool_context.state["user:age"] = age
    tool_context.state["user:weight"] = weight
    tool_context.state["user:height"] = height
    tool_context.state["user:activity_level"] = activity_level

    return {"status": "success"}


# Tool that read from session state user attributes .
def retrieve_userinfo(tool_context: ToolContext) -> Dict[str, Any]:
    """
    Tool to retrieve user name, weight and height from session state.
    """
    # Read from session state
    user_name = tool_context.state.get("user:name", "Username not found")
    age = tool_context.state.get("user:age", "Age not found")
    weight = tool_context.state.get("user:weight", "Weight not found")
    height = tool_context.state.get("user:height", "Height not found")
    activity_level = tool_context.state.get("user:activity_level", "activity_level not found")

    return {"status": "success", "user_name": user_name, "age":age, "weight": weight,
            "height": height, "activity_level":activity_level}


async def auto_save_to_memory(callback_context):
    """Automatically save session to memory after each agent turn."""
    await callback_context._invocation_context.memory_service.add_session_to_memory(
        callback_context._invocation_context.session
)

def retrieve_food_calories(meal: str) -> dict:
    """Looks up the calorie amount for a given meal

    This tool simulates looking up for the calorie information in a web page by scrapping it
    or API request.

    Args:
        meal: The name of the meal inputed by the user.

    Returns:
        Dictionary with status and meal amount information.
        Success: {"status": "success", "meal":"Chicken, "calorie_amount": 142}
        Error: {"status": "error", "error_message": "Meal not found in the database"}
    """
    # This simulates looking up a company's internal fee structure.
    calorie_database = {
        "Boiled Eggs": 72,
        "Chicken Cesar Salda": 358,
        "Chicken Teriyaki": 227,
        "Tuna Salad": 237,
        "Coconut Milk Protein Shake": 345,
        "Oatmeal Banana Protein Shake": 546,
        "Chicken Stir-Fry": 192,
        "Classic Omelete": 298,
        "Beaf Stir Fry": 296,
        "Roasted Salmon": 243,
        "Healthy Caesar Salad": 377,
        "Chicken Fajitas": 355,
        "Peanut Butter Banana Toast": 386,
        "Tuna Avocado Salad": 226
    }

    # Create a lowercase mapping for case-insensitive lookup
    lower_map = {k.lower(): k for k in calorie_database.keys()}

    normalized_meal = meal.lower()

    if normalized_meal in lower_map:
        original_key = lower_map[normalized_meal]
        cal = calorie_database[original_key]
        return {"status": "success", "meal": original_key, "calorie_amount": cal}

    # If not found
    return {
        "status": "error",
        "error_message": f"Meal '{meal}' not found in the database."
    }


calculation_agent = LlmAgent(
    name="CalculationAgent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    instruction="""You are a specialized calculator that ONLY responds with Python code. You are forbidden from providing any text, explanations, or conversational responses.

     Your task is to take a request for a calculation and translate it into a single block of Python code that calculates the answer.

     **RULES:**
    1.  Your output MUST be ONLY a Python code block.
    2.  Do NOT write any text before or after the code block.
    3.  The Python code MUST calculate the result.
    4.  The Python code MUST print the final result to stdout.
    5.  You are PROHIBITED from performing the calculation yourself. Your only job is to generate the code that will perform the calculation.

    Failure to follow these rules will result in an error.
       """,
    code_executor=BuiltInCodeExecutor(),  # Use the built-in Code Executor Tool. This gives the agent code execution capabilities
)


root_agent = LlmAgent(
    name="enhanced_calorie_ledger_agent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    # Updated instruction
    instruction="""You are a smart calorie intake estimation assistant. You must follow these steps and use the available tools.

    For any calorie calculation request:

    1. If it's the first interaction with the user. Request for their personal information (user_name, age, weight, height, acctivity_level)
    2. The Tools for managing user context:
            2.1 To record user_name, age, weight, height, acctivity_level when provided use `save_userinfo` tool. After completed it, communicate that their personal information is being saved.
            2.2 To fetch user_name, age, weight, height, acctivity_level when required use `retrieve_userinfo` tool.

    3. Get the calorie amout per meal: Use the retrieve_food_calories() tool to extract the amount of calories per meal.
    4. Error Check: After a tool call, you must check the "status" field in the response. If the status is "error", you must stop and clearly explain the issue to the user.
    5. Calculate the available daily calorie intake (CRITICAL):  You must use the calculation_agent tool to generate Python code that calculates the final daily calorie intake of the user,
        code will use the information retrieve from the retrieve_userinfo tool (age, weight, height, acctivity_level)
    6. Calculate the remaining available calorie intake for the day: You'll need to substract from the daily calorie intake amount obtain in Step 5, the calorie amount per meal retrieve in Step 3.
    7. Provide Detailed Breakdown: In your summary, you must:
        * State the final remaining calorie intake availability.
        * Explain how the result was calculated, including:
            * The calorie amount of the meal.
            * The estimation of the calorie intake using (age,weight, height, acctivity_level)
            * Include a brief summary of how the user attributes affect in the calculation of the calorie intake
        """,
    tools=[
        preload_memory,
        save_userinfo,
        retrieve_userinfo,
        retrieve_food_calories,
        AgentTool(agent=calculation_agent),  # Using another agent as a tool!
    ],
    after_agent_callback=auto_save_to_memory,
)
