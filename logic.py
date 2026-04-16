import numpy as np

def generate_data(num_users=20, num_days=30, seed=42):
    np.random.seed(seed)
    users = {}
    for i in range(num_users):
        uid = f"USR-{i+1:03d}"
        if i < 2:
            daily = np.random.uniform(80, 100, num_days)
        else:
            daily = np.random.uniform(10, 45, num_days)
        users[uid] = [round(float(x), 2) for x in daily]
    return users

def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i][1] <= right[j][1]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result += left[i:]
    result += right[j:]
    return result

def linear_search_violators(users, cap, min_times):
    flagged = []
    for uid, daily in users.items():
        count = 0
        for usage in daily:
            if usage > cap:
                count += 1
        if count > min_times:
            flagged.append((uid, count))
    return flagged

def broadcast_percent(users, cap):
    user_ids = list(users.keys())
    usage_array = np.array([users[uid] for uid in user_ids])
    percent_of_cap = (usage_array / cap) * 100
    return user_ids, usage_array, percent_of_cap

def flag_power_users(usage_array, user_ids):
    monthly_totals = usage_array.sum(axis=1)
    mu = float(np.mean(monthly_totals))
    sigma = float(np.std(monthly_totals))
    threshold = mu + 3 * sigma
    power = [(uid, float(monthly_totals[i])) for i, uid in enumerate(user_ids) if monthly_totals[i] > threshold]
    return power, mu, sigma, threshold, monthly_totals
