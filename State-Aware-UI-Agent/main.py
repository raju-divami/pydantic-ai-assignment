from pydantic_ai import Agent, RunContext
from fasthtml.common import *
import asyncio
import os
import logfire
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional

load_dotenv(override=True)
logfire.configure()
logfire.instrument_pydantic_ai()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

model = "gpt-4o-mini"

# Pydantic models for structured data
class Product(BaseModel):
    id: str
    name: str
    category: str
    price: float
    stock: int
    color: str

class OrderState(BaseModel):
    items: dict
    subtotal: float
    discount: float
    tax: float
    total: float

# Agent setup
system_prompt = """
You are an intelligent E-Commerce Assistant designed to help customers browse products, manage their cart, and track orders.

PRIMARY RESPONSIBILITIES:
- Help customers add and remove items from their cart
- Track inventory and provide stock availability
- Apply discounts and calculate pricing
- Process orders and generate order confirmations
- Provide product recommendations based on user queries
- Maintain awareness of cart state and order history

CONVERSATION GUIDELINES:
- Be friendly and helpful in all interactions
- Always confirm actions taken (e.g., "Added 2 laptops to cart")
- Provide clear pricing breakdowns
- Suggest related products when appropriate
- Track all changes to cart and order state

STATE AWARENESS:
- Monitor cart contents continuously
- Keep running totals of subtotal, tax, and final price
- Remember customer preferences from earlier in conversation
- Acknowledge when inventory changes affect availability
"""

agent = Agent(model, system_prompt=system_prompt)

# Store for managing application state
class Store:
    def __init__(self):
        self.catalog = {
            "L1": Product(id="L1", name="Laptop Pro", category="Electronics", price=999.99, stock=8, color="silver"),
            "M1": Product(id="M1", name="Wireless Mouse", category="Accessories", price=29.99, stock=25, color="black"),
            "K1": Product(id="K1", name="Mechanical Keyboard", category="Accessories", price=149.99, stock=12, color="white"),
            "MN1": Product(id="MN1", name="4K Monitor", category="Electronics", price=399.99, stock=5, color="black"),
            "H1": Product(id="H1", name="Noise-Canceling Headphones", category="Audio", price=199.99, stock=15, color="gray"),
            "W1": Product(id="W1", name="HD Webcam", category="Accessories", price=79.99, stock=20, color="black"),
        }
        # Create a mapping of product names to IDs for easier lookup
        self.name_to_id = {
            "laptop": "L1",
            "laptop pro": "L1",
            "mouse": "M1",
            "wireless mouse": "M1",
            "keyboard": "K1",
            "mechanical keyboard": "K1",
            "monitor": "MN1",
            "4k monitor": "MN1",
            "headphones": "H1",
            "noise-canceling headphones": "H1",
            "webcam": "W1",
            "hd webcam": "W1",
        }
        self.sessions = {}

    def create_session(self, session_id: str):
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "cart": {},
                "order_history": [],
                "applied_discount": 0,
                "notification": None
            }

    def add_to_cart(self, session_id: str, product_id: str, quantity: int) -> tuple[bool, str]:
        """Add product to cart. Returns (success, message)"""
        self.create_session(session_id)
        
        # Resolve product ID if it's a name
        if product_id not in self.catalog:
            product_id = self.name_to_id.get(product_id.lower(), product_id)
        
        product = self.catalog.get(product_id)
        
        if not product:
            return False, f"Product not found."
        
        if quantity > product.stock:
            return False, f"Only {product.stock} {product.name}(s) available in stock."
        
        if product.id in self.sessions[session_id]["cart"]:
            current_qty = self.sessions[session_id]["cart"][product.id]["quantity"]
            if current_qty + quantity > product.stock:
                return False, f"Cannot add {quantity}. Only {product.stock - current_qty} more available."
            self.sessions[session_id]["cart"][product.id]["quantity"] += quantity
        else:
            self.sessions[session_id]["cart"][product.id] = {
                "product": product,
                "quantity": quantity,
            }
        
        return True, f"Added {quantity} {product.name}(s) to cart."

    def remove_from_cart(self, session_id: str, product_id: str, quantity: Optional[int] = None) -> tuple[bool, str]:
        """Remove product from cart. Returns (success, message)"""
        self.create_session(session_id)
        
        if product_id not in self.sessions[session_id]["cart"]:
            return False, "Item not in cart."
        
        cart_qty = self.sessions[session_id]["cart"][product_id]["quantity"]
        product_name = self.sessions[session_id]["cart"][product_id]["product"].name
        
        if quantity is None or quantity >= cart_qty:
            del self.sessions[session_id]["cart"][product_id]
            return True, f"Removed {product_name} from cart."
        else:
            self.sessions[session_id]["cart"][product_id]["quantity"] -= quantity
            return True, f"Removed {quantity} {product_name}(s) from cart."

    def apply_discount(self, session_id: str, discount_percent: float) -> tuple[bool, str]:
        """Apply discount code. Returns (success, message)"""
        self.create_session(session_id)
        
        if discount_percent > 50:
            return False, "Discount cannot exceed 50%."
        
        self.sessions[session_id]["applied_discount"] = discount_percent
        return True, f"Applied {discount_percent}% discount!"

    def get_cart_totals(self, session_id: str) -> OrderState:
        """Calculate cart totals with current state"""
        self.create_session(session_id)
        cart = self.sessions[session_id]["cart"]
        
        subtotal = sum(item["product"].price * item["quantity"] for item in cart.values())
        discount = subtotal * (self.sessions[session_id]["applied_discount"] / 100)
        subtotal_after_discount = subtotal - discount
        tax = subtotal_after_discount * 0.1
        total = subtotal_after_discount + tax
        
        return OrderState(
            items={pid: item["quantity"] for pid, item in cart.items()},
            subtotal=subtotal,
            discount=discount,
            tax=tax,
            total=total
        )

    def checkout(self, session_id: str) -> tuple[bool, str, str]:
        """Process checkout. Returns (success, message, order_id)"""
        self.create_session(session_id)
        cart = self.sessions[session_id]["cart"]
        
        if not cart:
            return False, "Cart is empty.", ""
        
        # Deduct from inventory
        for product_id, item in cart.items():
            self.catalog[product_id].stock -= item["quantity"]
        
        order_id = f"ORD-{len(self.sessions[session_id]['order_history']) + 1:04d}"
        totals = self.get_cart_totals(session_id)
        
        self.sessions[session_id]["order_history"].append({
            "order_id": order_id,
            "items": cart.copy(),
            "totals": totals
        })
        
        # Clear cart and reset discount
        self.sessions[session_id]["cart"] = {}
        self.sessions[session_id]["applied_discount"] = 0
        
        return True, f"Order {order_id} confirmed!", order_id

# Initialize store and FastHTML
store = Store()
app, routes = fast_app(
    hdrs=(Script(src="https://cdn.tailwindcss.com", pico=False),)
)

message_histories = {}

@routes("/")
def index():
    session_id = "default"
    store.create_session(session_id)
    
    # Render catalog
    product_cards = Div(
        *[
            Div(
                Div(
                    H3(product.name, cls="text-lg font-bold text-gray-900"),
                    P(product.category, cls="text-xs text-gray-500 uppercase tracking-wide"),
                    Div(
                        P(f"${product.price:.2f}", cls="text-2xl font-black text-blue-600"),
                        P(f"Stock: {product.stock}", cls=f"text-sm font-semibold {'text-green-600' if product.stock > 5 else 'text-orange-600'}"),
                        cls="mt-3 space-y-1"
                    ),
                    cls="space-y-2"
                ),
                Div(
                    f"●",
                    cls=f"absolute top-3 right-3 w-4 h-4 rounded-full bg-{product.color}-400"
                ),
                cls=f"bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-4 border border-blue-200 hover:shadow-lg transition-shadow duration-300 relative"
            )
            for product in store.catalog.values()
        ],
        cls="grid grid-cols-2 md:grid-cols-3 gap-4"
    )
    
    return Div(
        # Header
        Div(
            H1("🛒 Smart E-Commerce Store", cls="text-3xl font-bold text-white"),
            P("AI-Powered Shopping Experience", cls="text-blue-100 text-sm"),
            cls="bg-gradient-to-r from-blue-600 to-indigo-600 px-8 py-4 shadow-lg"
        ),
        
        # Main Content
        Div(
            # Catalog Section
            Div(
                H2("📦 Available Products", cls="text-2xl font-bold text-gray-900 mb-4"),
                product_cards,
                cls="bg-white rounded-2xl shadow-lg p-8 mb-8"
            ),
            
            # Chat and Cart Layout
            Div(
                # Chat Section
                Div(
                    Div(
                        H2("💬 Shopping Assistant", cls="text-2xl font-bold text-gray-900 mb-2"),
                        P("Ask me to add items, check prices, or apply discounts!", cls="text-gray-600"),
                        cls="mb-4"
                    ),
                    Div(
                        Div(
                            "👋 Welcome! I'm your AI shopping assistant. Browse products above and ask me anything about your order!",
                            cls="bg-blue-50 border-l-4 border-blue-500 p-4 rounded text-gray-800 mb-4"
                        ),
                        id="chat-messages",
                        cls="space-y-3 min-h-[200px] max-h-[400px] overflow-y-auto bg-gray-50 p-4 rounded-lg"
                    ),
                    cls="flex-1"
                ),
                
                # Cart Section
                Div(
                    Div(
                        H2("🛍️ Your Cart", cls="text-2xl font-bold text-gray-900 mb-2"),
                        P("Items added to your order", cls="text-gray-600"),
                        cls="mb-4"
                    ),
                    Div(id="cart-display", cls="space-y-2 mb-4 min-h-[100px] bg-gray-50 p-4 rounded-lg"),
                    Div(id="totals-display", cls="space-y-2 bg-blue-50 p-4 rounded-lg border border-blue-200"),
                    cls="flex-1"
                ),
                
                cls="flex gap-8 mb-32"
            ),
            
            cls="px-8 py-6 max-w-7xl mx-auto"
        ),
        
        # Input Form
        Form(
            Div(
                Input(
                    id="msg",
                    name="msg",
                    placeholder="💭 Type your message... (e.g., 'Add 2 laptops and 3 mice')",
                    autofocus=True,
                    cls="flex-1 px-6 py-3 border-2 border-gray-300 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-200 outline-none text-lg"
                ),
                Button(
                    "Send ✨",
                    cls="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold px-8 py-3 rounded-xl shadow-lg hover:shadow-xl transition-all"
                ),
                cls="flex gap-3 items-center"
            ),
            id="form",
            cls="fixed bottom-0 left-0 right-0 bg-white shadow-2xl border-t border-gray-200 px-8 py-4",
            hx_post="/chat",
            hx_target="#chat-messages",
            hx_swap="beforeend",
            hx_on__after_request="this.reset();"
        ),
        
        cls="min-h-screen flex flex-col bg-gradient-to-br from-gray-50 to-blue-50"
    )

@routes('/chat')
async def chat(msg: str, session_id: str = "default"):
    """Handle chat messages and state updates"""
    import re
    logfire.info("chat endpoint", message=msg, session_id=session_id)
    
    if session_id not in message_histories:
        message_histories[session_id] = []
    
    store.create_session(session_id)
    
    # Get current state for agent context
    cart_state = store.get_cart_totals(session_id)
    cart_info = f"\nCurrent cart state: {len(cart_state.items)} unique items, subtotal: ${cart_state.subtotal:.2f}, total: ${cart_state.total:.2f}"
    
    # Run agent with context
    context_msg = msg + cart_info
    response = await agent.run(context_msg, message_history=message_histories[session_id])
    message_histories[session_id] = response.all_messages()
    
    # Process agent output for cart operations
    output = response.output
    msg_lower = msg.lower()
    
    # Handle ADD operations
    if any(keyword in msg_lower for keyword in ["add", "get", "buy"]):
        # Try to find product name and quantity
        for name_key, product_id in store.name_to_id.items():
            if name_key in msg_lower:
                # Extract quantity - look for pattern like "2 laptops" or "add 2 laptop"
                qty_patterns = [
                    rf'(\d+)\s+{re.escape(name_key)}',
                    rf'add\s+(\d+)\s+{re.escape(name_key)}',
                    rf'{re.escape(name_key)}s?\s+(\d+)',
                ]
                quantity = 1
                for pattern in qty_patterns:
                    qty_match = re.search(pattern, msg_lower)
                    if qty_match:
                        quantity = int(qty_match.group(1))
                        break
                
                success, msg_text = store.add_to_cart(session_id, product_id, quantity)
                output = f"✅ {msg_text}" if success else f"❌ {msg_text}"
                logfire.info("add_to_cart", product_id=product_id, quantity=quantity, success=success)
                break
    
    # Handle REMOVE operations
    elif any(keyword in msg_lower for keyword in ["remove", "delete"]):
        for name_key, product_id in store.name_to_id.items():
            if name_key in msg_lower:
                # Extract quantity
                qty_patterns = [
                    rf'(\d+)\s+{re.escape(name_key)}',
                    rf'remove\s+(\d+)\s+{re.escape(name_key)}',
                ]
                quantity = None
                for pattern in qty_patterns:
                    qty_match = re.search(pattern, msg_lower)
                    if qty_match:
                        quantity = int(qty_match.group(1))
                        break
                
                success, msg_text = store.remove_from_cart(session_id, product_id, quantity)
                output = f"✅ {msg_text}" if success else f"❌ {msg_text}"
                logfire.info("remove_from_cart", product_id=product_id, quantity=quantity, success=success)
                break
    
    # Handle DISCOUNT operations
    elif "discount" in msg_lower or "apply" in msg_lower:
        discount_match = re.search(r'(\d+)%', msg_lower)
        if discount_match:
            discount = int(discount_match.group(1))
            success, msg_text = store.apply_discount(session_id, discount)
            output = f"✅ {msg_text}" if success else f"❌ {msg_text}"
            logfire.info("apply_discount", discount=discount, success=success)
    
    # Handle CHECKOUT operations
    elif "checkout" in msg_lower or "order" in msg_lower or "pay" in msg_lower:
        success, msg_text, order_id = store.checkout(session_id)
        output = f"✅ {msg_text}" if success else f"❌ {msg_text}"
        logfire.info("checkout", success=success, order_id=order_id)
    
    # Get updated state after all operations
    totals = store.get_cart_totals(session_id)
    cart = store.sessions[session_id]["cart"]
    
    logfire.info("cart_state_after", cart_items=len(cart), subtotal=totals.subtotal, total=totals.total)
    
    # Render chat bubbles
    chat_bubble = Div(
        Div(msg, cls="bg-blue-600 text-white px-4 py-2 rounded-2xl rounded-tr-none inline-block max-w-xs"),
        cls="text-right mb-3"
    )
    
    response_bubble = Div(
        Div(output, cls="bg-gray-200 text-gray-900 px-4 py-2 rounded-2xl rounded-tl-none inline-block max-w-xs"),
        cls="text-left mb-3"
    )
    
    # Render cart items
    cart_items_html = Div(
        *[
            Div(
                f"{item['product'].name} x {item['quantity']}",
                Span(f"${item['product'].price * item['quantity']:.2f}", cls="float-right font-bold text-blue-600"),
                cls="flex justify-between py-2 border-b border-gray-200 text-sm"
            )
            for item in cart.values()
        ] if cart else [
            P("Cart is empty", cls="text-gray-500 italic text-sm py-2")
        ],
        id="cart-display",
        cls="space-y-0"
    )
    
    # Render totals
    totals_html = Div(
        Div(
            "Subtotal",
            Span(f"${totals.subtotal:.2f}", cls="font-bold"),
            cls="flex justify-between py-2 text-sm"
        ),
        Div(
            f"Discount ({store.sessions[session_id]['applied_discount']}%)",
            Span(f"-${totals.discount:.2f}", cls="font-bold text-green-600"),
            cls="flex justify-between py-2 text-sm"
        ) if store.sessions[session_id]['applied_discount'] > 0 else "",
        Div(
            "Tax",
            Span(f"${totals.tax:.2f}", cls="font-bold"),
            cls="flex justify-between py-2 text-sm border-t border-gray-300 pt-2"
        ),
        Div(
            "Total",
            Span(f"${totals.total:.2f}", cls="font-bold text-lg text-blue-600"),
            cls="flex justify-between py-3 text-lg font-bold border-t-2 border-blue-300 mt-2"
        ),
        id="totals-display",
        cls="space-y-0"
    )
    
    # Return with HTMX out-of-band swaps
    cart_items_html.attrs['hx-swap-oob'] = 'outerHTML'
    totals_html.attrs['hx-swap-oob'] = 'outerHTML'
    
    return Div(chat_bubble, response_bubble, cart_items_html, totals_html)

if __name__ == "__main__":
    serve(port=5000)