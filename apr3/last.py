import pandas as pd
import re

# === Step 1: Function to parse Apriori output file ===
def parse_apriori_output(filepath, label):
    with open(filepath, 'r') as f:
        content = f.read()

    # Extract frequent itemsets
    itemsets = re.findall(r"Item: \((.*?)\), Support = ([0-9.]+)", content)
    itemsets = [(tuple(eval("("+i+")")), float(s)) for i, s in itemsets]

    # Extract rules
    rules = re.findall(r"Rule: \((.*?)\) ==> \((.*?)\), Confidence = ([0-9.]+)", content)
    rules = [(tuple(eval("("+lhs+")")), tuple(eval("("+rhs+")")), float(conf)) for lhs, rhs, conf in rules]

    return {
        'label': label,
        'itemsets': itemsets,
        'rules': rules
    }

# === Step 2: Load all segments ===
segments = [
    parse_apriori_output('o1utput.txt', '2002–2007'),
    parse_apriori_output('o2utput.txt', '2008–2014'),
    parse_apriori_output('o3utput.txt', '2015–2020')
]

# === Step 3: Combine Frequent Itemsets ===
all_itemsets = set()
for segment in segments:
    all_itemsets.update([item for item, _ in segment['itemsets']])

itemsets_data = []
for item in sorted(all_itemsets):
    row = {'Itemset': item}
    for segment in segments:
        match = [support for it, support in segment['itemsets'] if it == item]
        row[segment['label']] = match[0] if match else 0.0
    itemsets_data.append(row)

itemsets_df = pd.DataFrame(itemsets_data)

# === Step 4: Combine Rules ===
all_rules = set()
for segment in segments:
    all_rules.update([(lhs, rhs) for lhs, rhs, _ in segment['rules']])

rules_data = []
for lhs, rhs in sorted(all_rules):
    row = {'Rule': f"{lhs} ⇒ {rhs}"}
    for segment in segments:
        match = [conf for l, r, conf in segment['rules'] if l == lhs and r == rhs]
        row[segment['label']] = match[0] if match else 0.0
    rules_data.append(row)

rules_df = pd.DataFrame(rules_data)

# === Step 5: Print or Export Results ===
print("\n=== Frequent Itemsets Comparison Table ===\n")
print(itemsets_df.to_string(index=False))

print("\n=== Association Rules Comparison Table ===\n")
print(rules_df.to_string(index=False))

# Optional: Export to CSV
itemsets_df.to_csv("comparison_itemsets.csv", index=False)
rules_df.to_csv("comparison_rules.csv", index=False)