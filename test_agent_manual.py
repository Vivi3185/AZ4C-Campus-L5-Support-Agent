import json

from support.agent import handle
from support.tools import ToolBox

with open("data/orders.json") as f:
    orders = json.load(f)

with open("data/policy.json") as f:
    policy = json.load(f)

# Select an actual customer and order
order = next(
    o for o in orders
    if o["status"] in ["shipped", "out_for_delivery"]
)

tools = ToolBox(
    orders,
    policy,
    order["customer_email"]
)

conversation = [
    {
        "role": "user",
        "content": f"Where is my order {order['order_id']}?"
    }
]

result = handle(
    conversation,
    tools,
    tools.approver(True)
)

print("AGENT RESPONSE:")
print(result)

print("\nTOOL CALLS:")
print(tools.calls)