import csv

def save_to_csv(data, filename):
    with open(filename, "w", newline='', encoding="utf-8") as f:
        fieldnames = ["url", "title"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)