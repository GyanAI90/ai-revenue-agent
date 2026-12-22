from app.industries import (
    get_industry_profile,
    get_supported_industries,
)


print("\n========== INDUSTRY TEST ==========")

industries = get_supported_industries()

print("Supported industries:")
for industry in industries:
    print(f"- {industry}")


print("\n--- Real Estate ---")

real_estate = get_industry_profile("real_estate")

print(real_estate.get_profile_info())


print("\n--- Medical ---")

medical = get_industry_profile("medical")

print(medical.get_profile_info())

print("\n===================================")