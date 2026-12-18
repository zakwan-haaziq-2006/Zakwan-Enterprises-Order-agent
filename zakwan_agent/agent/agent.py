from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from config import get_settings
from zakwan_agent.prompts.prompt import SYSTEM_PROMPT
from zakwan_agent.tools.order_tools import (calculate_order_total, get_order, prepare_order)
from zakwan_agent.tools.product_tools import (get_product, list_products)


s = get_settings()

TOOLS = [get_product, list_products, calculate_order_total, get_order, prepare_order]

root_agent = Agent(
    model=s.model_name,
    name='zakwan_enterprises_agent',
    description="A helpful Zakwan Enterprises Purchase agent which can assist user to buy product",
    instruction=SYSTEM_PROMPT,
    tools=TOOLS,
)

fallback_agent = Agent(
    model=LiteLlm(model="groq/openai/gpt-oss-120b"),
    name='zakwan_enterprises_groq_agent',
    description="A helpful Zakwan Enterprises Purchase agent which can assist user to buy product",
    instruction=SYSTEM_PROMPT,
    tools=TOOLS,
)
