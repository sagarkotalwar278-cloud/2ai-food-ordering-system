def recommend_food(orders, foods):
    if not foods:
        return []

    # Find categories from previous orders
    preferred = []

    for order in orders:
        items = order["food_items"].lower()

        for food in foods:
            if food["name"].lower() in items:
                preferred.append(food["category"])

    # Recommend matching category first
    recommendations = []

    for food in foods:
        if food["category"] in preferred:
            recommendations.append(food)

    # If no history, show popular foods
    if not recommendations:
        recommendations = list(foods)[:3]

    # Remove duplicates
    unique = []
    ids = set()

    for food in recommendations:
        if food["id"] not in ids:
            unique.append(food)
            ids.add(food["id"])

    return unique[:3]

def chatbot_response(message, foods):
    message = message.lower()

    if "vegetarian" in message or "veg" in message:
        result = [
            food for food in foods
            if "veg" in food["name"].lower()
        ]

        if result:
            return "Try: " + ", ".join(
                food["name"] for food in result
            )

        return "I recommend our Veg Sandwich 🥪"

    if "pizza" in message:
        return "You should try our Margherita Pizza 🍕"

    if "burger" in message:
        return "Our Cheese Burger 🍔 is a great choice!"

    if "under" in message:
        for word in message.split():
            if word.isdigit():
                price = int(word)

                result = [
                    food for food in foods
                    if food["price"] <= price
                ]

                if result:
                    return "Try: " + ", ".join(
                        food["name"] for food in result
                    )

    if "recommend" in message or "suggest" in message:
        return "I suggest trying our Margherita Pizza 🍕!"

    return "I can suggest food by category, price, pizza, burger, or vegetarian options."
def smart_food_search(query, foods):
    query = query.lower().strip()

    results = []

    # Extract price
    max_price = None

    words = query.split()

    for i, word in enumerate(words):
        if word.isdigit():
            max_price = int(word)

    for food in foods:
        name = food["name"].lower()
        description = food["description"].lower()
        category = food["category"].lower()

        score = 0

        # Match food name
        if any(word in name for word in words):
            score += 3

        # Match category
        if any(word in category for word in words):
            score += 2

        # Match description
        if any(word in description for word in words):
            score += 1

        # Price filtering
        if max_price is not None:
            if float(food["price"]) <= max_price:
                score += 2
            else:
                score = 0

        if score > 0:
            results.append((score, food))

    results.sort(key=lambda x: x[0], reverse=True)

    return [food for score, food in results]

def personalized_recommendation(preferences, foods):
    results = []

    for food in foods:
        score = 0

        name = food.get("name", "").lower()
        category = food.get("category", "").lower()
        description = food.get("description", "").lower()

        # Category preference
        if preferences.get("category"):
            if preferences["category"].lower() in category:
                score += 3

        # Spicy preference
        if preferences.get("spicy"):
            if preferences["spicy"].lower() in description:
                score += 2

        # Vegetarian preference
        if preferences.get("type"):
            if preferences["type"].lower() in description:
                score += 3

        # Budget preference
        if preferences.get("max_price") is not None:
            if food.get("price", 0) <= preferences["max_price"]:
                score += 2

        if score > 0:
            results.append((score, food))

    results.sort(key=lambda x: x[0], reverse=True)

    return [food for score, food in results]

def detect_food_craving(text, foods):
    text = text.lower()

    craving_keywords = {
        "spicy": ["spicy", "hot", "masala", "chilli"],
        "sweet": ["sweet", "dessert", "chocolate", "cake", "ice cream"],
        "cheesy": ["cheese", "cheesy", "cheesey"],
        "light": ["light", "healthy", "salad", "less"],
        "filling": ["filling", "heavy", "hungry", "meal"],
        "crispy": ["crispy", "crunchy", "fried"],
        "cold": ["cold", "cool", "refreshing", "drink"]
    }

    detected_craving = None

    for craving, keywords in craving_keywords.items():
        if any(word in text for word in keywords):
            detected_craving = craving
            break

    results = []

    for food in foods:
        score = 0

        name = food.get("name", "").lower()
        description = food.get("description", "").lower()
        category = food.get("category", "").lower()

        combined_text = name + " " + description + " " + category

        if detected_craving:
            if detected_craving in combined_text:
                score += 5

        for word in text.split():
            if word in combined_text:
                score += 2

        if score > 0:
            results.append((score, food))

    results.sort(key=lambda x: x[0], reverse=True)

    return [food for score, food in results]