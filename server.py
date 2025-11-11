from flask import Flask, request, jsonify

app = Flask(__name__)

orders = []

@app.route('/')
def home():
    return "Backend is live 🚀"

@app.route('/new_order', methods=['POST'])
def new_order():
    data = request.get_json()
    orders.append(data)
    print("🆕 New order received:", data)
    return jsonify({"status": "success", "message": "Order received"})

if __name__ == "__main__":
    app.run(debug=True)
