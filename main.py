import tkinter as tk
from tkinter import scrolledtext
import pandas as pd
from itertools import combinations


def load_data(file_path, percentage):
    # loading data from file
    df = pd.read_csv(file_path)
    num_rows = int(len(df) * (percentage / 100))
    df = df.iloc[:num_rows]
    # create transactions list grouped by Member_number and Date columns
    # each transaction include number of purchased items
    transactions = df.groupby(['Member_number', 'Date'])['itemDescription'].apply(list).tolist()
    return transactions


def get_frequent_items(transactions, min_support):
    item_counts = {} # dictionary to save each item and its count number

    # count how many times an item appeared in all the transactions
    for transaction in transactions:
        for item in transaction:
            item_counts[item] = item_counts.get(item, 0) + 1

    frequent_items = set()
    for item, count in item_counts.items():
        # include the items that equal or greater than the minimum support threshold
        if count >= min_support:
            frequent_items.add(item)

    return frequent_items


def generate_candidates(prev_frequent, k): # generate k-itemsets candidates
    candidates = []
    # convert previous frequent to set to merge them easily
    prev_frequent = [set(item) for item in prev_frequent]

    for i in range(len(prev_frequent)):
        for j in range(i + 1, len(prev_frequent)):
            union_set = prev_frequent[i] | prev_frequent[j]
            if len(union_set) == k:
                candidates.append(union_set)

    return candidates


def count_candidates(transactions, candidate_itemsets):
    candidate_counts = {tuple(itemset): 0 for itemset in candidate_itemsets}

    # count how many transactions contain each candidate itemset
    for transaction in transactions:
        for itemset in candidate_itemsets:
            if itemset.issubset(transaction):
                candidate_counts[tuple(itemset)] += 1

    return candidate_counts


def apriori(transactions, min_support, min_confidence):
    frequent_itemsets = []
    # get frequent 1-itemsets candidates
    frequent_items = get_frequent_items(transactions, min_support)
    current_frequent = [{item} for item in frequent_items]

    k = 2
    while current_frequent:
        frequent_itemsets.extend(current_frequent)

        candidate_itemsets = generate_candidates(current_frequent, k)
        candidate_counts = count_candidates(transactions, candidate_itemsets)

        current_frequent = []
        for itemset, count in candidate_counts.items():
            # include the itemsets that equal or greater than the minimum support threshold
            if count >= min_support:
                current_frequent.append(set(itemset))

        k += 1

    # association rules
    rules = []
    for itemset in frequent_itemsets:
        if len(itemset) > 1:
            for i in range(1, len(itemset)):
                for LHS in combinations(itemset, i):
                    LHS = set(LHS)
                    RHS = itemset - LHS

                    support_itemset = sum(1 for transaction in transactions if itemset.issubset(transaction)) / len(
                        transactions)
                    support_antecedent = sum(
                        1 for transaction in transactions if LHS.issubset(transaction)) / len(transactions)
                    confidence = support_itemset / support_antecedent if support_antecedent > 0 else 0

                    if confidence >= min_confidence:
                        rules.append((LHS, RHS, support_itemset, confidence))

    return frequent_itemsets, rules


def run_apriori_algo():
    try:
        min_support_percent = float(support_entry.get()) / 100
        min_confidence = float(confidence_entry.get()) / 100
        percentage = int(percentage_entry.get())

        if not (0 < percentage <= 100):
            raise ValueError("Percentage must be between 1 and 100.")

        transactions = load_data("Groceries data.csv", percentage)

        min_support = min_support_percent * len(transactions)

        frequent_itemsets, rules = apriori(transactions, min_support, min_confidence)

        output_text.config(state=tk.NORMAL)
        output_text.delete(1.0, tk.END)

        output_text.insert(tk.END, f"Number of unique transactions: {len(transactions)}\n")
        output_text.insert(tk.END, f"Data Used: {percentage}%\n")
        output_text.insert(tk.END, "Frequent Itemsets:\n")
        for itemset in frequent_itemsets:
            output_text.insert(tk.END, f"{itemset}\n")

        output_text.insert(tk.END, "\nAssociation Rules:\n")
        for antecedent, consequent, support, confidence in rules:
            output_text.insert(tk.END, f"{set(antecedent)} -> {set(consequent)} : (Support = {support:.3f}, Confidence = {confidence:.3f})\n")

        output_text.config(state=tk.DISABLED)

    except ValueError:
        output_text.config(state=tk.NORMAL)
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, "Invalid input! Please enter valid numbers.")
        output_text.config(state=tk.DISABLED)


root = tk.Tk()
root.title("Apriori Algorithm")
root.geometry("1000x650")

tk.Label(root, text="Minimum support count:").pack()
support_entry = tk.Entry(root)
support_entry.pack()

tk.Label(root, text="Minimum confidence percentage:").pack()
confidence_entry = tk.Entry(root)
confidence_entry.pack()

tk.Label(root, text="The percentage of the data needed to be read: ").pack()
percentage_entry = tk.Entry(root)
percentage_entry.pack()

tk.Button(root, text="Run Apriori", command=run_apriori_algo).pack()

output_text = scrolledtext.ScrolledText(root, height=30, width=100, state=tk.DISABLED)
output_text.pack()

root.mainloop()
