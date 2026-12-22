from faker import Faker
from database import get_connection
from psycopg.rows import dict_row
from datetime import date, timedelta

fake = Faker("pl_PL")


def get_customers():
    query = """
        SELECT customer_id, registration_date
        FROM sales.customers;
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_last_order_numbers():
    query = """
        SELECT
            SPLIT_PART(order_number, '-', 2)::INTEGER AS order_year,
            MAX(SPLIT_PART(order_number, '-', 3)::INTEGER) AS last_number
        FROM sales.orders
        GROUP BY order_year;
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()

    return {
        row["order_year"]: row["last_number"]
        for row in rows
    }


def generate_order_number(order_date, last_numbers):
    year = order_date.year
    number = last_numbers.get(year, 0) + 1
    last_numbers[year] = number

    return f"ORD-{year}-{number:03d}"


def generate_order(customers, last_numbers):
    customer = fake.random_element(elements=customers)

    order_date = fake.date_between(
        start_date=max(
            customer["registration_date"],
            date(2024, 1, 1)
        ),
        end_date="today"
    )

    order_number = generate_order_number(
        order_date, last_numbers
    )

    required_date = order_date + timedelta(
        days=fake.random_int(min=7, max=30)
    )

    status = fake.random_element(elements=[
        "New", "Confirmed", "In Production",
        "Shipped", "Delivered", "Cancelled"
    ])

    delivery_date = None

    if status == "Delivered":
        delivery_date = required_date + timedelta(
            days=fake.random_int(min=-5, max=10)
        )

        if delivery_date > date.today():
            delivery_date = None
            status = "In Production"

    return [
        order_number,
        customer["customer_id"],
        order_date,
        required_date,
        delivery_date,
        status,
        fake.random_int(min=0, max=100)
    ]


def seed_orders(n):
    customers = get_customers()
    last_numbers = get_last_order_numbers()

    orders = [
        generate_order(customers, last_numbers)
        for _ in range(n)
    ]

    query = """
        INSERT INTO sales.orders (
            order_number,
            customer_id,
            order_date,
            required_date,
            delivery_date,
            status,
            shipping_cost
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s);
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.executemany(query, orders)
            result = cursor.rowcount

    print(f"Inserted orders: {result}")


if __name__ == "__main__":
    seed_orders(5000)