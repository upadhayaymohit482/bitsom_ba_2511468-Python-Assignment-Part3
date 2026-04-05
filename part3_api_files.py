# Part 3 - File I/O, APIs & Exception Handling
# Theme: Product Explorer & Error-Resilient Logger
# Submission file: part3_api_files.py

"""
This file includes all 4 tasks:
1. File Read & Write Basics
2. API Integration
3. Exception Handling
4. Logging to File

Before running:
    pip install requests

Repository checklist:
- part3_api_files.py
- python_notes.txt
- error_log.txt
"""

import json
from datetime import datetime
import requests


# ============================================================
# Common File Names and Constants
# ============================================================

FILE_NAME = "python_notes.txt"
ERROR_LOG_FILE = "error_log.txt"
BASE_URL = "https://dummyjson.com/products"
TIMEOUT = 5

NOTES = [
    "Topic 1: Variables store data. Python is dynamically typed.",
    "Topic 2: Lists are ordered and mutable.",
    "Topic 3: Dictionaries store key-value pairs.",
    "Topic 4: Loops automate repetitive tasks.",
    "Topic 5: Exception handling prevents crashes."
]

EXTRA_LINES = [
    "Topic 6: Functions help organize code and improve readability.",
    "Topic 7: File handling helps store and retrieve data from files."
]


# ============================================================
# Task 4 Helper - Logger
# ============================================================

def log_error(function_name, error_type, message):
    """
    Write a timestamped error entry to error_log.txt in append mode.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] ERROR in {function_name}: {error_type} — {message}\n"

    try:
        with open(ERROR_LOG_FILE, "a", encoding="utf-8") as file:
            file.write(entry)
    except Exception as error:
        print(f"Logging failed: {error}")


# ============================================================
# Task 1 - File Read & Write Basics
# ============================================================

def write_notes(file_name):
    with open(file_name, "w", encoding="utf-8") as file:
        for line in NOTES:
            file.write(line + "\n")
    print("File written successfully.")


def append_notes(file_name):
    with open(file_name, "a", encoding="utf-8") as file:
        for line in EXTRA_LINES:
            file.write(line + "\n")
    print("Lines appended successfully.")


def read_notes(file_name):
    with open(file_name, "r", encoding="utf-8") as file:
        return file.readlines()


def print_numbered_lines(lines):
    print("\nContents of python_notes.txt:")
    for index, line in enumerate(lines, start=1):
        print(f"{index}. {line.strip()}")


def search_keyword(lines, keyword):
    matches = []
    for line in lines:
        if keyword.lower() in line.lower():
            matches.append(line.strip())
    return matches


def run_task_1():
    print("=" * 80)
    print("TASK 1 - FILE READ & WRITE BASICS")
    print("=" * 80)

    try:
        write_notes(FILE_NAME)
        append_notes(FILE_NAME)

        lines = read_notes(FILE_NAME)
        print_numbered_lines(lines)
        print(f"\nTotal number of lines in the file: {len(lines)}")

        keyword = input("\nEnter a keyword to search in the notes: ").strip()
        matches = search_keyword(lines, keyword)

        if matches:
            print(f"\nLines containing '{keyword}':")
            for match in matches:
                print(match)
        else:
            print(f"\nNo lines found containing the keyword '{keyword}'.")

    except FileNotFoundError:
        print("Error: The file could not be found.")
        log_error("run_task_1", "FileNotFoundError", "The notes file could not be found.")
    except PermissionError:
        print("Error: Permission denied while accessing the file.")
        log_error("run_task_1", "PermissionError", "Permission denied while accessing the notes file.")
    except Exception as error:
        print(f"An unexpected error occurred in Task 1: {error}")
        log_error("run_task_1", type(error).__name__, str(error))


# ============================================================
# Task 2 - API Integration
# ============================================================

def fetch_json(url, method="GET", payload=None, function_name="fetch_json"):
    """
    Makes GET or POST request and safely returns JSON response.
    """
    try:
        if method == "GET":
            response = requests.get(url, timeout=TIMEOUT)
        elif method == "POST":
            response = requests.post(url, json=payload, timeout=TIMEOUT)
        else:
            print("Unsupported HTTP method.")
            log_error(function_name, "ValueError", "Unsupported HTTP method used.")
            return None

        if response.status_code in (200, 201):
            return response.json()

        print(f"Request failed with status code: {response.status_code}")
        log_error(function_name, "HTTPStatusError", f"Received status code {response.status_code} for URL {url}")
        return None

    except requests.exceptions.ConnectionError:
        print("Connection failed. Please check your internet.")
        log_error(function_name, "ConnectionError", "No connection could be made")
    except requests.exceptions.Timeout:
        print("Request timed out. Try again later.")
        log_error(function_name, "Timeout", f"Request timed out for URL {url}")
    except Exception as error:
        print(f"An unexpected error occurred: {error}")
        log_error(function_name, type(error).__name__, str(error))

    return None


def print_products_table(products, heading):
    print(f"\n{heading}")
    print("-" * 95)
    print(f"{'ID':<4}| {'Title':<32}| {'Category':<18}| {'Price':<10}| {'Rating':<7}")
    print("-" * 95)

    for product in products:
        product_id = product.get("id", "")
        title = str(product.get("title", ""))[:31]
        category = str(product.get("category", ""))[:17]
        price = product.get("price", "")
        rating = product.get("rating", "")

        print(f"{product_id:<4}| {title:<32}| {category:<18}| ${price:<9}| {rating:<7}")

    print("-" * 95)


def run_task_2():
    print("\n" + "=" * 80)
    print("TASK 2 - API INTEGRATION")
    print("=" * 80)

    products_data = fetch_json(f"{BASE_URL}?limit=20", function_name="fetch_products")
    if not products_data or "products" not in products_data:
        print("Could not fetch products data.")
        return

    products = products_data["products"]
    print_products_table(products, "Step 1 - First 20 Products")

    filtered_products = [product for product in products if product.get("rating", 0) >= 4.5]
    filtered_products.sort(key=lambda item: item.get("price", 0), reverse=True)
    print_products_table(
        filtered_products,
        "Step 2 - Products with Rating >= 4.5 (Sorted by Price Descending)"
    )

    laptops_data = fetch_json(f"{BASE_URL}/category/laptops", function_name="fetch_laptops")
    if laptops_data and "products" in laptops_data:
        laptops = laptops_data["products"]
        print("\nStep 3 - Laptop Products")
        print("-" * 50)
        for laptop in laptops:
            print(f"{laptop.get('title', 'N/A')} - ${laptop.get('price', 'N/A')}")
        print("-" * 50)
    else:
        print("Could not fetch laptop products.")

    new_product = {
        "title": "My Custom Product",
        "price": 999,
        "category": "electronics",
        "description": "A product I created via API"
    }

    post_response = fetch_json(
        f"{BASE_URL}/add",
        method="POST",
        payload=new_product,
        function_name="add_product"
    )
    if post_response:
        print("\nStep 4 - POST Response from Server")
        print(json.dumps(post_response, indent=4))
    else:
        print("Could not complete the POST request.")


# ============================================================
# Task 3 - Exception Handling
# ============================================================

def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Cannot divide by zero"
    except TypeError:
        return "Error: Invalid input types"


def read_file_safe(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        log_error("read_file_safe", "FileNotFoundError", f"File '{filename}' not found")
    finally:
        print("File operation attempt complete.")


def lookup_product(product_id):
    """
    Look up one product by ID with exception handling and HTTP status checks.
    """
    try:
        response = requests.get(f"{BASE_URL}/{product_id}", timeout=TIMEOUT)

        if response.status_code == 404:
            print("Product not found.")
            log_error("lookup_product", "HTTPError", f"404 Not Found for product ID {product_id}")
        elif response.status_code == 200:
            product = response.json()
            print(f"Title: {product.get('title', 'N/A')}, Price: ${product.get('price', 'N/A')}")
        else:
            print(f"Request returned status code: {response.status_code}")
            log_error("lookup_product", "HTTPStatusError", f"Unexpected status code {response.status_code} for product ID {product_id}")

    except requests.exceptions.ConnectionError:
        print("Connection failed. Please check your internet.")
        log_error("lookup_product", "ConnectionError", "No connection could be made")
    except requests.exceptions.Timeout:
        print("Request timed out. Try again later.")
        log_error("lookup_product", "Timeout", f"Request timed out for product ID {product_id}")
    except Exception as error:
        print(f"An unexpected error occurred: {error}")
        log_error("lookup_product", type(error).__name__, str(error))


def product_lookup_loop():
    print("\nPart D - Product Lookup Loop")

    while True:
        user_input = input("Enter a product ID to look up (1–100), or 'quit' to exit: ").strip()

        if user_input.lower() == "quit":
            print("Exiting product lookup.")
            break

        try:
            product_id = int(user_input)

            if product_id < 1 or product_id > 100:
                print("Warning: Please enter an integer between 1 and 100.")
                continue

            lookup_product(product_id)

        except ValueError:
            print("Warning: Invalid input. Please enter a whole number between 1 and 100, or 'quit'.")


def run_task_3():
    print("\n" + "=" * 80)
    print("TASK 3 - EXCEPTION HANDLING")
    print("=" * 80)

    print("\nPart A - Guarded Calculator")
    print("safe_divide(10, 2) =", safe_divide(10, 2))
    print("safe_divide(10, 0) =", safe_divide(10, 0))
    print('safe_divide("ten", 2) =', safe_divide("ten", 2))

    print("\nPart B - Guarded File Reader")
    print("\nReading python_notes.txt:")
    file_content = read_file_safe("python_notes.txt")
    if file_content is not None:
        print(file_content)

    print("Reading ghost_file.txt:")
    missing_content = read_file_safe("ghost_file.txt")
    if missing_content is not None:
        print(missing_content)

    product_lookup_loop()


# ============================================================
# Task 4 - Logging to File
# ============================================================

def trigger_logged_connection_error():
    """
    Intentionally trigger a connection error using an unreachable URL.
    """
    print("\nTriggering ConnectionError log entry...")
    bad_url = "https://this-host-does-not-exist-xyz.com/api"

    try:
        requests.get(bad_url, timeout=TIMEOUT)
    except requests.exceptions.ConnectionError:
        print("Connection failed. Please check your internet.")
        log_error("fetch_products", "ConnectionError", "No connection could be made")
    except requests.exceptions.Timeout:
        print("Request timed out. Try again later.")
        log_error("fetch_products", "Timeout", f"Request timed out for URL {bad_url}")
    except Exception as error:
        print(f"An unexpected error occurred: {error}")
        log_error("fetch_products", type(error).__name__, str(error))


def trigger_logged_http_error():
    """
    Intentionally trigger an HTTP-style error by requesting a missing product.
    """
    print("\nTriggering HTTP error log entry...")

    try:
        response = requests.get(f"{BASE_URL}/999", timeout=TIMEOUT)

        if response.status_code != 200:
            print("Product not found.")
            log_error("lookup_product", "HTTPError", "404 Not Found for product ID 999")
        else:
            product = response.json()
            print(f"Unexpectedly found product: {product.get('title', 'N/A')}")

    except requests.exceptions.ConnectionError:
        print("Connection failed. Please check your internet.")
        log_error("lookup_product", "ConnectionError", "No connection could be made")
    except requests.exceptions.Timeout:
        print("Request timed out. Try again later.")
        log_error("lookup_product", "Timeout", "Request timed out while checking product ID 999")
    except Exception as error:
        print(f"An unexpected error occurred: {error}")
        log_error("lookup_product", type(error).__name__, str(error))


def print_error_log():
    print("\nContents of error_log.txt:")
    print("-" * 80)

    try:
        with open(ERROR_LOG_FILE, "r", encoding="utf-8") as file:
            content = file.read()

        if content.strip():
            print(content)
        else:
            print("error_log.txt is empty.")

    except FileNotFoundError:
        print("error_log.txt does not exist yet.")
    except Exception as error:
        print(f"Could not read log file: {error}")

    print("-" * 80)


def run_task_4():
    print("\n" + "=" * 80)
    print("TASK 4 - LOGGING TO FILE")
    print("=" * 80)

    trigger_logged_connection_error()
    trigger_logged_http_error()
    print_error_log()


# ============================================================
# Main Program
# ============================================================

def main():
    run_task_1()
    run_task_2()
    run_task_3()
    run_task_4()


if __name__ == "__main__":
    main()
