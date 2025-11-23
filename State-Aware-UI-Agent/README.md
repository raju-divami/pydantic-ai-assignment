# State-Aware-UI-Agent 🛒

An intelligent E-Commerce web application that combines AI-powered conversational shopping with real-time state management. Built with FastHTML, Pydantic AI, and GPT-4, this project demonstrates how AI agents can maintain awareness of application state while providing natural language interactions.

## 🌟 Features

### AI-Powered Shopping Assistant
- **Natural Language Processing**: Chat with an AI assistant to manage your shopping experience
- **Conversational Commerce**: Add, remove, and manage cart items through natural conversation
- **Smart Recommendations**: Get product suggestions and pricing information
- **State-Aware Responses**: The AI maintains context of your cart and previous interactions

### Real-Time Cart Management
- **Dynamic Cart Updates**: Add/remove items with instant UI updates using HTMX
- **Inventory Tracking**: Real-time stock availability and validation
- **Smart Pricing**: Automatic calculation of subtotals, discounts, and taxes
- **Discount Codes**: Apply percentage-based discounts through chat

### Modern UI/UX
- **Responsive Design**: Built with Tailwind CSS for mobile and desktop
- **Real-Time Updates**: HTMX-powered interactions without page reloads
- **Visual Feedback**: Color-coded stock levels and status indicators
- **Clean Interface**: Gradient backgrounds and modern card layouts

## 🏗️ Architecture

### Technology Stack
- **Backend Framework**: [FastHTML](https://fastht.ml/) - Python-based web framework
- **AI Agent**: [Pydantic AI](https://ai.pydantic.dev/) - Structured AI agent framework
- **LLM Model**: OpenAI GPT-4o-mini
- **Frontend**: Tailwind CSS + HTMX
- **Observability**: Logfire for monitoring and debugging
- **Data Validation**: Pydantic models for type-safe data structures

### Key Components

#### 1. **Agent System**
```python
- System Prompt: Defines AI assistant personality and capabilities
- State Context: Injects current cart state into agent conversations
- Message History: Maintains conversation context across interactions
```

#### 2. **Store Management**
```python
class Store:
    - catalog: Product inventory with pricing and stock
    - sessions: User session data (cart, orders, discounts)
    - name_to_id: Product name resolution mapping
```

#### 3. **State Models**
```python
class Product: id, name, category, price, stock, color
class OrderState: items, subtotal, discount, tax, total
```

## 📦 Product Catalog

The demo includes 6 sample products:
- **Laptop Pro** - $999.99 (Electronics)
- **Wireless Mouse** - $29.99 (Accessories)
- **Mechanical Keyboard** - $149.99 (Accessories)
- **4K Monitor** - $399.99 (Electronics)
- **Noise-Canceling Headphones** - $199.99 (Audio)
- **HD Webcam** - $79.99 (Accessories)

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- OpenAI API Key
- pip package manager

### Installation

1. **Clone the repository**
```bash
cd State-Aware-UI-Agent
```

2. **Install dependencies**
```bash
pip install pydantic-ai fasthtml logfire python-dotenv pydantic
```

3. **Set up environment variables**
Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

4. **Run the application**
```bash
python main.py
```

5. **Open your browser**
Navigate to `http://localhost:5000`

## 💬 Usage Examples

### Adding Items to Cart
- "Add 2 laptops to my cart"
- "Get me 3 wireless mice"
- "I want to buy a keyboard"

### Managing Cart
- "Remove 1 laptop from my cart"
- "Delete the mouse"
- "Show me my cart"

### Applying Discounts
- "Apply 10% discount"
- "Can I use a 20% coupon?"

### Checkout
- "Checkout"
- "I want to place my order"
- "Process my payment"

## 🔍 How It Works

### State Management Flow
1. **User sends message** via chat interface
2. **Agent receives context** including current cart state
3. **Natural Language Processing** extracts intent (add/remove/discount/checkout)
4. **Regex Pattern Matching** identifies products and quantities
5. **Store operations** update session state
6. **HTMX updates** refresh cart and totals in real-time
7. **AI generates response** acknowledging the action

### Session Management
- Each user gets a unique session ID (default: "default" for demo)
- Sessions maintain:
  - Cart items with quantities
  - Applied discount percentage
  - Order history
  - Message history for context

### Inventory Control
- Stock validation before adding items
- Prevents over-purchasing
- Real-time stock updates after checkout
- Visual indicators for low stock (< 5 items)

## 🎨 UI Components

### Product Display
- Grid layout with product cards
- Price, stock, and category information
- Color-coded stock indicators
- Hover effects for better UX

### Chat Interface
- Message history with user/assistant bubbles
- Auto-scroll for new messages
- Input field with auto-focus
- Status emojis (✅/❌) for confirmations

### Cart Display
- Line items with quantities and prices
- Subtotal, discount, tax breakdown
- Grand total with emphasis
- Empty state handling

## 🔧 Configuration

### Discount Rules
- Maximum discount: 50%
- Applied at checkout
- Can be changed through chat

### Tax Rate
- Fixed at 10% of subtotal after discount
- Applied automatically during checkout

### Model Selection
Change the AI model in `main.py`:
```python
model = "gpt-4o-mini"  # Can use gpt-4, gpt-3.5-turbo, etc.
```

## 📊 Logging and Monitoring

The application uses Logfire for comprehensive logging:
- Chat interactions
- Cart operations (add/remove/discount/checkout)
- Cart state snapshots
- Success/failure status for all operations

## 🛠️ Extending the Project

### Adding New Products
Update the `Store.__init__` catalog:
```python
"ID": Product(id="ID", name="Product Name", category="Category", 
              price=99.99, stock=10, color="blue")
```

### Custom Discount Logic
Modify `Store.apply_discount()` method

### Additional Payment Methods
Extend `Store.checkout()` with payment gateway integration

### Multi-language Support
Update the system prompt and add translation logic

## 🐛 Known Limitations

- Single session handling (no multi-user persistence)
- No database integration (in-memory storage)
- Limited product recommendation engine
- No user authentication
- No payment processing

## 🤝 Contributing

This is a demonstration project showcasing AI agent state management. Feel free to fork and extend!

## 📝 License

This project is open source and available for educational purposes.

## 🙏 Acknowledgments

- Built with [FastHTML](https://fastht.ml/)
- Powered by [Pydantic AI](https://ai.pydantic.dev/)
- AI by [OpenAI](https://openai.com/)
- Monitoring by [Logfire](https://logfire.pydantic.dev/)

## 📧 Support

For questions or issues, please open an issue in the repository.

---

**Built with ❤️ using AI-powered state management**
