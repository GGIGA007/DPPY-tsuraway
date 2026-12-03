"""Larb TCG"""

NATIONS = [
    "Dragon Empire", "Dark States", "Brandt Gate",
    "Keter Sanctuary", "Stoicheia", "Lyrical Monasterium",
]
MAX_GRADE, PLAYSET, PLAYSET_DISCOUNT, LOW_STOCK = 4, 4, 0.10, 2

cards, sales, customers = [], [], {}


def read_text(prompt):
    while not (val := input(prompt).strip()):
        print("Error: input cannot be empty.")
    return val


def read_num(prompt, cast=int, minimum=0, maximum=None, strict_min=False):
    while True:
        try:
            num = cast(input(prompt).strip())
        except ValueError:
            print(f"Error: please enter a valid {'whole number' if cast is int else 'number'}.")
            continue
        if (num <= minimum if strict_min else num < minimum):
            print(f"Error: value must be {'>' if strict_min else '>='} {minimum}.")
        elif maximum is not None and num > maximum:
            print(f"Error: value must be <= {maximum}.")
        else:
            return num


def choose_nation():
    for i, n in enumerate(NATIONS, 1):
        print(f"  {i}. {n}")
    return NATIONS[read_num("Nation (1-6): ", int, 1, len(NATIONS)) - 1]


def find_card(card_id):
    return next((c for c in cards if c["id"] == card_id), None)


def print_card(c):
    print(f"  [{c['id']}] {c['name']} | {c['nation']} | Grade {c['grade']} | "
          f"{c['price']:.2f} THB | stock {c['stock']} | sold {c['sold']}")


def calc_total(price, qty):
    discount = PLAYSET_DISCOUNT if qty >= PLAYSET else 0
    return round(price * qty * (1 - discount), 2)


def add_card():
    card_id = read_text("Card ID (e.g. DE-001): ").upper()
    if find_card(card_id):
        return print("Error: this card ID already exists.")
    cards.append({
        "id": card_id,
        "name": read_text("Card name: "),
        "nation": choose_nation(),
        "grade": read_num(f"Grade (0-{MAX_GRADE}): ", int, 0, MAX_GRADE),
        "price": read_num("Price (THB): ", float, 0, strict_min=True),
        "stock": read_num("Stock quantity: ", int, 0),
        "sold": 0,
    })
    print("Card added successfully!")


def view_cards():
    if not cards:
        return print("No cards in the shop yet.")
    choice = input("1. All cards\n2. Filter by nation\nChoose: ").strip()
    if choice == "1":
        selected = cards
    elif choice == "2":
        nation = choose_nation()
        selected = [c for c in cards if c["nation"] == nation]
    else:
        return print("Invalid choice.")
    print(f"--- {len(selected)} card(s) ---")
    for c in selected:
        print_card(c)


def update_or_remove_card():
    card = find_card(read_text("Card ID: ").upper())
    if not card:
        return print("Error: card not found.")
    print_card(card)
    choice = input("1. Change price\n2. Remove this card\nChoose: ").strip()
    if choice == "1":
        card["price"] = read_num("New price (THB): ", float, 0, strict_min=True)
        print("Price updated!")
    elif choice == "2":
        if card["stock"] > 0:
            print("Error: cannot remove, there is still stock.")
        else:
            cards.remove(card)
            print("Card removed.")
    else:
        print("Invalid choice.")


def sell_card():
    customer = read_text("Customer name: ").title()
    card = find_card(read_text("Card ID to sell: ").upper())
    if not card:
        return print("Error: card not found.")
    if card["stock"] == 0:
        return print("Error: this card is out of stock.")
    qty = read_num("Quantity: ", int, 1)
    if qty > card["stock"]:
        return print(f"Error: only {card['stock']} left in stock.")

    total = calc_total(card["price"], qty)
    card["stock"] -= qty
    card["sold"] += qty
    sales.append({"customer": customer, "card_id": card["id"], "qty": qty, "total": total})
    customers[customer] = customers.get(customer, 0) + total
    print(f"Sold {qty} x {card['name']} to {customer}: {total:.2f} THB")
    if qty >= PLAYSET:
        print(f"(Playset discount of {int(PLAYSET_DISCOUNT * 100)}% applied!)")


def restock_card():
    card = find_card(read_text("Card ID to restock: ").upper())
    if not card:
        return print("Error: card not found.")
    card["stock"] += read_num("Quantity to add: ", int, 1)
    print(f"New stock of {card['name']}: {card['stock']}")


def search_and_summary():
    choice = input(
        "1. Search by card name\n2. Sort by price (high to low)\n"
        "3. Low-stock alert\n4. Sales report\nChoose: "
    ).strip()
    if choice == "1":
        kw = read_text("Keyword: ").lower()
        res = [c for c in cards if kw in c["name"].lower()]
        print(f"Matching records: {len(res)}")
        for c in res:
            print_card(c)
    elif choice == "2":
        for c in sorted(cards, key=lambda c: c["price"], reverse=True):
            print_card(c)
    elif choice == "3":
        low = [c for c in cards if c["stock"] <= LOW_STOCK]
        print(f"Cards with stock <= {LOW_STOCK}: {len(low)}")
        for c in low:
            print_card(c)
    elif choice == "4":
        if not sales:
            return print("No sales yet.")
        print(f"Total revenue: {sum(s['total'] for s in sales):.2f} THB ({len(sales)} sales)")
        if cards:
            best = max(cards, key=lambda c: c["sold"])
            print(f"Best seller: {best['name']} ({best['sold']} sold)")
        top = max(customers, key=customers.get)
        print(f"Top customer: {top} ({customers[top]:.2f} THB)\nRevenue by nation:")
        rev = {}
        for s in sales:
            if (c := find_card(s["card_id"])):
                rev[c["nation"]] = rev.get(c["nation"], 0) + s["total"]
        for nation, money in rev.items():
            print(f"  {nation}: {money:.2f} THB")
    else:
        print("Invalid choice.")


def main():
    menu = (
        "\n===== Larb TCG =====\n"
        "1. Add Card\n2. View Cards\n3. Update / Remove Card\n"
        "4. Sell Card\n5. Restock Card\n6. Search and Summary\n7. Exit\nChoose: "
    )
    actions = {
        "1": add_card, "2": view_cards, "3": update_or_remove_card,
        "4": sell_card, "5": restock_card, "6": search_and_summary,
    }
    while (choice := input(menu).strip()) != "7":
        actions.get(choice, lambda: print("Invalid choice, please enter 1-7."))()
    print("Goodbye!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
