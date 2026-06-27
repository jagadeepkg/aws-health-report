def calculate_earning(agent_name, parcels, rate):
    earning = parcels * rate
    print(agent_name, "earned:", earning)

# Now call it for each agent — one line each
calculate_earning("Ravi", 45, 8.5)
calculate_earning("Priya", 38, 8.5)
calculate_earning("Kumar", 52, 8.5)