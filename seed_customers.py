from faker import Faker
from database import get_connection

fake = Faker("pl_PL")

def generate_customer():
    return [
    fake.company(),
    fake.nip(),
    fake.name(),
    fake.email(),
    fake.phone_number(),
    fake.city(),
    fake.administrative_unit(),
    'Poland',
    fake.random_element(elements=["B2B", "B2C"]),
    fake.random_int(min=0, max=15),
    fake.random_int(min=5000, max=100000, step=1000),
    fake.date_between(start_date="-10y", end_date="today"),
    fake.boolean()
    ]

# MY QUERRY
# INSERT INTO sales.customers (company_name, tax_id, contact_name, email, phone, city, region, country, customer_type, discount_percent, credit_limit, registration_date, is_active)
#         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
#         RETURNING customer_id;

# customer = generate_customer()

def seed_customers(n):
    customers = [generate_customer() for _ in range(n)]

    # Tutaj Twój dotychczasowy kod
    # odpowiedzialny za zapis do bazy.

# company_name = "Python Manufacturing Sp. z o.o."

    with get_connection() as conn:
        print("Connected to PostgreSQL")
        with conn.cursor() as cursor:
            query = """
            INSERT INTO sales.customers (company_name, tax_id, contact_name, email, phone, city, region, country, customer_type, discount_percent, credit_limit, registration_date, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
            """
                
            cursor.executemany(query, customers)
            result = cursor.rowcount
            print(f"Inserted customers: {result}")
  
if __name__ == "__main__":
    seed_customers(100)