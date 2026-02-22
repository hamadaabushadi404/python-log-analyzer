import sys

def extract_ip(line):
    parts = line.replace(",", " ").replace(";", " ").split()
    for p in parts:
        if p.count(".") == 3:
            nums = p.split(".")
            if len(nums) == 4 and all(n.isdigit() for n in nums):
                if all(0 <= int(n) <= 255 for n in nums):
                    return p
    return None

def extract_user(line):
    lower = line.lower()
    keys = ["user=", "username=", "user:", "username:"]
    for k in keys:
        if k in lower:
            idx = lower.find(k) + len(k)
            rest = line[idx:].strip()
            if rest:
                user = rest.split()[0].strip().strip(",").strip(";")
                user = user.replace('"', '').replace("'", "")
                if user:
                    return user
    return None

def is_failed(line):
    l = line.lower()
    bad_words = ["failed", "failure", "invalid", "denied", "unauthorized", "wrong password"]
    return any(w in l for w in bad_words)

def is_success(line):
    l = line.lower()
    good_words = ["success", "accepted", "logged in", "authentication succeeded", "authorized"]
    return any(w in l for w in good_words)

def top_k(counter_dict, k=5):
    items = list(counter_dict.items())
    items.sort(key=lambda x: x[1], reverse=True)
    return items[:k]

def main():
    if len(sys.argv) < 2:
        print("Usage: python log_analyzer.py <log_file.txt>")
        return

    path = sys.argv[1]

    try:
        f = open(path, "r", encoding="utf-8", errors="ignore")
    except:
        print("Error: couldn't open file:", path)
        return

    total_lines = 0
    failed_count = 0
    success_count = 0

    ip_counts = {}
    user_counts = {}

    for line in f:
        total_lines += 1

        if is_failed(line):
            failed_count += 1
        if is_success(line):
            success_count += 1

        ip = extract_ip(line)
        if ip:
            ip_counts[ip] = ip_counts.get(ip, 0) + 1

        user = extract_user(line)
        if user:
            user_counts[user] = user_counts.get(user, 0) + 1

    f.close()

    print("\n============================")
    print("SOC LOG ANALYZER - REPORT")
    print("============================")
    print("File:", path)
    print("Total lines:", total_lines)
    print("Failed indicators:", failed_count)
    print("Success indicators:", success_count)

    print("\nTop IPs:")
    if ip_counts:
        for ip, c in top_k(ip_counts, 5):
            print(f"- {ip}  ({c})")
    else:
        print("- No IPs detected")

    print("\nTop Users:")
    if user_counts:
        for u, c in top_k(user_counts, 5):
            print(f"- {u}  ({c})")
    else:
        print("- No usernames detected")

    print("\nTip:")
    print("- If your log uses different keywords, edit the word lists inside the script.")
    print("============================\n")

if __name__ == "__main__":
    main()
