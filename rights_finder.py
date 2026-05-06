import csv
import requests

# Option 3: Search the Federal Register API for healthcare law and regulation documents
def search_federal_register_api(keyword):
    url = "https://www.federalregister.gov/api/v1/documents.json"

    params = {
        "conditions[term]": keyword,
        "per_page": 5,
        "order": "newest"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        return data.get("results", [])

    except requests.exceptions.RequestException as error:
        print("Unable to connect to Federal Register API.")
        print("Error details:", error)
        return []

# establishing age groups for user to choose from
AGE_GROUPS = ["Minor", "Adult", "Older Adult"]

# Return the text typed or from CSV with extra spaces removed
def select_text(text):
    return text.strip()

# Load the data from the rights CSV file and store in a dictionary of dictionaries
def load_data(filename):
    rights = {}

    with open(filename, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            category = select_text(row["category"])
            age_group = select_text(row["age_group"])

            # if category isn't already in the dictionary, add
            if category not in rights:
                rights[category] = {}

            # if age group isn't already in the category, add
            if age_group not in rights[category]:
                rights[category][age_group] = []

            # add one rights entry to the list for the category and age group
            rights[category][age_group].append({
                "subtopic": select_text(row["subtopic"]),
                "summary": select_text(row["summary"]),
                "source_name": select_text(row["source_name"]),
                "source_url": select_text(row["source_url"])
            })
    return rights

# return sorted list of rights categories
def retrieve_categories(rights):
    # Return a sorted list of the available categories
    return sorted(rights.keys())

# print a numbered menu for user
def print_menu(options, label):
    # Print a numbered menu
    print(label)

    for i in range(len(options)):
        print(str(i + 1) + ". " + options[i])

# user chooses option from menu
def retrieve_menu_choice(options, label):
    # Prompt the user to choose from a numbered menu
    print_menu(options, label)
    choice = input("Enter a number: ")

    while not choice.isdigit() or int(choice) < 1 or int(choice) > len(options):
        print ("Please enter a valid number")
        choice = input("Enter a number: ")

    return options[int(choice) - 1]

# Find rights for the selected category and age group
def find_rights(rights, category, age_group):
    results = []

    if category in rights:
        if "All" in rights[category]:
            results += rights[category]["All"]

        if age_group in rights[category]:
            results += rights[category][age_group]

    return results

# Search rights based on a keyword
def search_rights(rights, keyword):
    results = []
    keyword = select_text(keyword).lower()

    for category in rights:
        for age_group in rights[category]:
            for row in rights[category][age_group]:
                search_text = (
                    category + " " +
                    age_group + " " +
                    row["subtopic"] + " " +
                    row["summary"] + " " +
                    row["source_name"]
                ).lower()

                if keyword in search_text:
                    result = row.copy()
                    result["category"] = category
                    result ["age_group"] = age_group
                    results.append(result)
    return results

# Print the results of what rights were identified for user
def print_results(category, age_group, results):
    print()
    print("Patient Rights")
    print("Category: " + category)
    print("Age group: " + age_group)
    print("-" * 50)

    if len(results) == 0:
        print("No matching rights identified for that category and age group.")
    else:
        for row in results:
            print()
            print(row["subtopic"].upper())
            print("- " + row["summary"])
            print("Source: " + row["source_name"])
            print("URL: " + row["source_url"])

    print()
    print("Disclaimer: This tool does not provide legal advice, it provides legal information")

# Print keyword search results
def print_searchresults(keyword, results):
    print()
    print("Search Results")
    print("Keyword: " + keyword)
    print("-" * 50)

    if len(results) == 0:
        print("No matching rights found.")
    else:
        for row in results:
            print()
            print("Category: " + row["category"])
            print("Age group: " + row["age_group"])
            print(row["subtopic"].upper())
            print("- " + row["summary"])
            print("Source: " + row["source_name"])
            print("URL: " + row["source_url"])
    print()
    print("Disclaimer: This tool does not provide legal advice, it provides legal information")

# Printing the API results
def print_federal_register_results(results):
    print()
    print("Related Federal Healthcare Law and Regulation Results")
    print("-" * 50)

    if len(results) == 0:
        print("No related results found.")
    else:
        for document in results:
            title = document.get("title") or "No title"
            publication_date = document.get("publication_date") or "No date"
            document_type = document.get("type") or "No type"
            url = document.get("html_url") or document.get("pdf_url") or "No URL"

            print()
            print("Title: " + title)
            print("Date: " + publication_date)
            print("Type: " + document_type)
            print("URL: " + url)

# Main tool function
def main():
    rights = load_data("rights.csv")

    print("Patient Legal Rights Tool")
    print("This tool assists users in learning about their healthcare rights given their age")
    print("This tool does not provide legal advice, it provides legal information")
    print()

    print("Choose how you want to use the tool:")
    print("1. Browse rights by category and age group")
    print("2. Search rights by keyword")
    print("3. Search related healthcare regulations")
    choice = input("Enter a number: ")

    while choice != "1" and choice != "2" and choice != "3":
        print("Please enter a valid number")
        choice = input("Enter a number: ")

    # Option 1: Browse rights by category and age group
    if choice == "1":
        categories = retrieve_categories(rights)
        category = retrieve_menu_choice(categories, "Choose a rights category:")
        print()
        age_group = retrieve_menu_choice(AGE_GROUPS, "Choose an age group:")

        results = find_rights(rights, category, age_group)
        print_results(category, age_group, results)

    # Option 2: Search rights using a keyword
    elif choice == "2":
        keyword = input("Enter a keyword to search, like records, privacy, or discrimination: ")
        results = search_rights(rights, keyword)
        print_searchresults(keyword, results)

    # Option 3: Search live federal healthcare regulations using the Federal Register API
    elif choice == "3":
        keyword = input("Enter a healthcare law keyword: ")
        results = search_federal_register_api(keyword)
        print_federal_register_results(results)
main()
