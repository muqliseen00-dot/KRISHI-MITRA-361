"""
KRISHI MITRA 360° - Agronomic Knowledge Base & Transparent Formula Catalog
Calibrated to UAS Bangalore, UAS Dharwad, and ICAR Packages of Practice.
Shared by FarmPlanningAgent and InputPlanningAgent so formulas are never duplicated.
"""

CROP_AGRONOMIC_PROFILES = {
    "Tomato": {
        "display_name": "Tomato (ಟೊಮೇಟೊ)",
        "duration_days": 105,
        "recommended_varieties": ["Arka Rakshak (F1 Hybrid)", "Arka Samrat", "Arka Vikas"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "suitable_soils": ["Red Loamy", "Sandy Loam", "Alluvial"],
        "ideal_ph": (6.0, 7.5),
        "seed_rate_per_acre": {"qty": 6500, "unit": "seedlings", "formula": "6,500 nursery seedlings/acre (60×45 cm spacing)"},
        "seed_benchmark_price": {"price": 0.60, "unit": "₹ / seedling", "label": "RSK / Certified Nursery Benchmark"},
        "npk_per_acre_kg": {"urea": 95.0, "dap": 98.0, "mop": 85.0},
        "organic_per_acre": {"fym_tonnes": 8.0, "vermicompost_kg": 500.0, "neem_cake_kg": 150.0, "jeevamrutha_litres": 200.0},
        "labour_days_per_acre": 42,
        "machinery_hours_per_acre": 6.0,
        "protection_per_acre": {"item": "Neem Oil 10,000 ppm + Yellow Sticky Traps + Preventive Trichoderma/Copper", "qty": 3.0, "unit": "spray/trap units", "benchmark_cost": 1800.0},
        "irrigation_cycles": 28,
        "kc_mid": 1.15,
        "activity_offsets": [
            (-7, "Land Preparation & Raised Bed Making", "Land Preparation", "High", "Deep ploughing, 8 t/acre FYM incorporation, and 90 cm raised beds improve root aeration.", "UASB Vegetable Package of Practices"),
            (-3, "Soil Testing & Basal Nutrient Check", "Soil Testing", "Medium", "Verify pH (6.0–7.5) and NPK status before basal fertilizer placement.", "ICAR Soil Health Guidelines"),
            (-1, "Seed / Seedling Preparation & Trichoderma Dip", "Seed Preparation", "High", "Dip 25-day seedlings in Pseudomonas/Trichoderma solution to suppress damping-off.", "UASB Horticulture Advisory"),
            (0, "Transplanting on Raised Beds", "Sowing", "High", "Transplant healthy seedlings in late afternoon at 60×45 cm spacing with light irrigation.", "UASB Vegetable Package of Practices"),
            (20, "Staking, Side-Shoot Pruning & First Top-Dressing", "Nutrient Management", "High", "Provide bamboo/wire staking for Arka Rakshak and apply split nitrogen/potash.", "UASB Vegetable Package of Practices"),
            (35, "Flowering Stage Moisture & Blight Monitoring", "Crop Monitoring", "High", "Inspect lower leaves weekly for Early Blight/Leaf Curl; verify drip moisture at 15 cm depth.", "ICAR Integrated Pest Management"),
            (70, "Harvest Preparation, Crate Grading & Market Check", "Harvest Preparation", "High", "Arrange ventilated crates and compare nearby APMC net realization before picking.", "KSAMB / Krishi Mitra Market Protocol"),
        ],
    },
    "Ragi": {
        "display_name": "Finger Millet / Ragi (ರಾಗಿ)",
        "duration_days": 115,
        "recommended_varieties": ["GPU-28", "ML-365", "Indaf-8", "KMR-301"],
        "seasons": ["Kharif", "Summer"],
        "suitable_soils": ["Red Loamy", "Sandy Loam", "Laterite", "Alluvial"],
        "ideal_ph": (5.0, 7.8),
        "seed_rate_per_acre": {"qty": 4.0, "unit": "kg", "formula": "4.0 kg certified seed/acre (drill sowing)"},
        "seed_benchmark_price": {"price": 95.0, "unit": "₹ / kg", "label": "RSK Subsidized Seed Benchmark"},
        "npk_per_acre_kg": {"urea": 65.0, "dap": 55.0, "mop": 35.0},
        "organic_per_acre": {"fym_tonnes": 4.0, "vermicompost_kg": 300.0, "neem_cake_kg": 100.0, "jeevamrutha_litres": 200.0},
        "labour_days_per_acre": 20,
        "machinery_hours_per_acre": 4.5,
        "protection_per_acre": {"item": "Azospirillum Seed Treatment + Neem Kernel Extract (preventive)", "qty": 1.5, "unit": "treatment units", "benchmark_cost": 650.0},
        "irrigation_cycles": 6,
        "kc_mid": 1.0,
        "activity_offsets": [
            (-10, "Primary Tillage & FYM Incorporation", "Land Preparation", "High", "Plough twice across slope and mix 4 t/acre FYM for moisture conservation.", "UASB Dryland Agronomy Guide"),
            (-3, "Soil Health Card Verification", "Soil Testing", "Medium", "Check soil N/P/K and pH before basal fertilizer application.", "ICAR Soil Health Guidelines"),
            (-1, "Seed Treatment with Azospirillum", "Seed Preparation", "High", "Treat 4 kg/acre GPU-28 seeds with Azospirillum @ 25 g/kg to boost root nodulation.", "UASB Millet Package of Practices"),
            (0, "Line Sowing (30×10 cm Spacing)", "Sowing", "High", "Sow at 2–3 cm depth during optimal soil moisture window.", "UASB Millet Package of Practices"),
            (25, "Intercultural Hoeing & Thinning + Top-Dressing", "Nutrient Management", "High", "Weed at 20–25 DAS and top-dress remaining nitrogen when soil is moist.", "UASB Millet Package of Practices"),
            (55, "Flowering / Earhead Emergence Monitoring", "Crop Monitoring", "Medium", "Monitor for neck blast during humid spells; avoid standing water.", "ICAR Millet IPM"),
            (108, "Dry Weather Check & Harvest Preparation", "Harvest Preparation", "High", "Schedule earhead harvesting during a 3-day dry forecast window.", "KSNDMC / UASB Advisory"),
        ],
    },
    "Paddy": {
        "display_name": "Paddy / Rice (ಭತ್ತ)",
        "duration_days": 135,
        "recommended_varieties": ["BPT-5204 (Sona Masoori)", "IR-64", "Jyothi", "Jaya"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "suitable_soils": ["Clayey", "Black Clayey", "Alluvial", "Red Loamy"],
        "ideal_ph": (5.0, 7.2),
        "seed_rate_per_acre": {"qty": 25.0, "unit": "kg", "formula": "25.0 kg seed/acre (transplanted nursery)"},
        "seed_benchmark_price": {"price": 52.0, "unit": "₹ / kg", "label": "RSK Seed Benchmark"},
        "npk_per_acre_kg": {"urea": 85.0, "dap": 55.0, "mop": 42.0},
        "organic_per_acre": {"fym_tonnes": 5.0, "vermicompost_kg": 400.0, "neem_cake_kg": 120.0, "jeevamrutha_litres": 200.0},
        "labour_days_per_acre": 32,
        "machinery_hours_per_acre": 6.5,
        "protection_per_acre": {"item": "Pseudomonas Seed Treatment + Pheromone Traps (Stem Borer)", "qty": 2.0, "unit": "IPM units", "benchmark_cost": 1100.0},
        "irrigation_cycles": 24,
        "kc_mid": 1.25,
        "activity_offsets": [
            (-21, "Nursery Bed Preparation & Seed Soaking", "Seed Preparation", "High", "Prepare wet nursery bed and treat 25 kg/acre seed before soaking.", "UASB Rice Package of Practices"),
            (-5, "Main Field Puddling & Green Manure Incorporation", "Land Preparation", "High", "Level field and incorporate 5 t/acre FYM/green manure.", "UASB Rice Package of Practices"),
            (0, "Transplanting 21-Day Seedlings", "Sowing", "High", "Transplant 2–3 seedlings/hill at 20×15 cm spacing with shallow 2 cm water.", "UASB Rice Package of Practices"),
            (25, "Active Tillering AWD Irrigation & Urea Split", "Nutrient Management", "High", "Use Alternate Wetting & Drying (AWD) to save water before top-dressing.", "IRRI / UASB Water Management"),
            (55, "Panicle Initiation Blast & Stem Borer Scouting", "Crop Monitoring", "High", "Check leaf blast lesions during humid weather; consult KVK before spraying.", "ICAR Rice IPM"),
            (125, "Drain Field 10 Days Before Harvest", "Harvest Preparation", "High", "Drain standing water at physiological maturity for uniform ripening.", "UASB Rice Package of Practices"),
        ],
    },
    "Maize": {
        "display_name": "Maize / Corn (ಮೆಕ್ಕೆಜೋಳ)",
        "duration_days": 100,
        "recommended_varieties": ["NAH-1137 (Hema)", "NAH-2049", "NK-6240"],
        "seasons": ["Kharif", "Rabi"],
        "suitable_soils": ["Red Loamy", "Black Clayey", "Sandy Loam"],
        "ideal_ph": (5.8, 7.8),
        "seed_rate_per_acre": {"qty": 8.0, "unit": "kg", "formula": "8.0 kg hybrid seed/acre (60×20 cm spacing)"},
        "seed_benchmark_price": {"price": 320.0, "unit": "₹ / kg", "label": "Karnataka Hybrid Seed Benchmark"},
        "npk_per_acre_kg": {"urea": 100.0, "dap": 65.0, "mop": 42.0},
        "organic_per_acre": {"fym_tonnes": 4.0, "vermicompost_kg": 350.0, "neem_cake_kg": 100.0, "jeevamrutha_litres": 200.0},
        "labour_days_per_acre": 18,
        "machinery_hours_per_acre": 4.5,
        "protection_per_acre": {"item": "Fall Armyworm Pheromone Traps + Neem 1500 ppm", "qty": 2.0, "unit": "IPM units", "benchmark_cost": 950.0},
        "irrigation_cycles": 10,
        "kc_mid": 1.15,
        "activity_offsets": [
            (-7, "Ridge & Furrow Land Preparation", "Land Preparation", "High", "Ensure proper drainage furrows as maize is sensitive to waterlogging.", "UASB Maize Package of Practices"),
            (0, "Dibbling / Line Sowing (60×20 cm)", "Sowing", "High", "Sow 8 kg/acre at 4 cm depth with basal DAP & MOP.", "UASB Maize Package of Practices"),
            (20, "Whorl Scouting for Fall Armyworm & Earthing Up", "Crop Monitoring", "High", "Inspect whorls early; install 4 pheromone traps/acre.", "ICAR FAW Advisory"),
            (35, "Knee-High Nitrogen Top-Dressing", "Nutrient Management", "High", "Apply split urea along rows followed by light irrigation.", "UASB Maize Package of Practices"),
            (92, "Cob Drying & Harvest Preparation", "Harvest Preparation", "Medium", "Harvest when husk turns dry and grain moisture drops below 20%.", "UASB Maize Package of Practices"),
        ],
    },
    "Sugarcane": {
        "display_name": "Sugarcane (ಕಬ್ಬು)",
        "duration_days": 345,
        "recommended_varieties": ["Co-86032", "Co-62175", "VCF-0517"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "suitable_soils": ["Black Clayey", "Alluvial", "Red Loamy"],
        "ideal_ph": (6.0, 8.0),
        "seed_rate_per_acre": {"qty": 30.0, "unit": "quintals setts", "formula": "30 Quintals (~15,000 two-budded setts)/acre"},
        "seed_benchmark_price": {"price": 360.0, "unit": "₹ / quintal setts", "label": "Local Nursery Setts Benchmark"},
        "npk_per_acre_kg": {"urea": 160.0, "dap": 110.0, "mop": 85.0},
        "organic_per_acre": {"fym_tonnes": 10.0, "vermicompost_kg": 600.0, "neem_cake_kg": 200.0, "jeevamrutha_litres": 250.0},
        "labour_days_per_acre": 52,
        "machinery_hours_per_acre": 8.0,
        "protection_per_acre": {"item": "Sett Carbendazim/Bio-dip + Trichogramma Cards", "qty": 3.0, "unit": "IPM units", "benchmark_cost": 1500.0},
        "irrigation_cycles": 38,
        "kc_mid": 1.25,
        "activity_offsets": [
            (-14, "Deep Sub-soiling & Ridges/Furrows", "Land Preparation", "High", "Prepare 90–120 cm wide furrows and mix 10 t/acre FYM.", "UASB Sugarcane Package"),
            (-1, "Two-Budded Sett Treatment", "Seed Preparation", "High", "Treat setts against red rot and smut prior to planting.", "UASB Sugarcane Package"),
            (0, "Sett Planting in Furrows", "Sowing", "High", "Plant treated setts end-to-end with light basal irrigation.", "UASB Sugarcane Package"),
            (45, "First Earthing-Up & Nutrient Split", "Nutrient Management", "High", "Apply split Urea + MOP and practice trash mulching to save 30% water.", "UASB Sugarcane Package"),
            (120, "Grand Growth Irrigation & Propping", "Irrigation", "Medium", "Maintain consistent root-zone moisture during cane elongation.", "UASB Sugarcane Package"),
            (330, "Brix Maturity Check & Mill Schedule", "Harvest Preparation", "High", "Coordinate mill harvest permit when Brix reaches 18–20%.", "Karnataka Sugar Mill Protocol"),
        ],
    },
    "Onion": {
        "display_name": "Onion (ಈರುಳ್ಳಿ)",
        "duration_days": 115,
        "recommended_varieties": ["Arka Kalyan", "Bhima Super", "Bellary Red"],
        "seasons": ["Kharif", "Rabi"],
        "suitable_soils": ["Red Loamy", "Sandy Loam", "Black Clayey"],
        "ideal_ph": (6.0, 7.5),
        "seed_rate_per_acre": {"qty": 3.5, "unit": "kg", "formula": "3.5 kg seed/acre via raised nursery"},
        "seed_benchmark_price": {"price": 1400.0, "unit": "₹ / kg", "label": "Certified Seed Benchmark"},
        "npk_per_acre_kg": {"urea": 75.0, "dap": 65.0, "mop": 60.0},
        "organic_per_acre": {"fym_tonnes": 6.0, "vermicompost_kg": 400.0, "neem_cake_kg": 150.0, "jeevamrutha_litres": 200.0},
        "labour_days_per_acre": 35,
        "machinery_hours_per_acre": 5.0,
        "protection_per_acre": {"item": "Blue Sticky Traps (Thrips) + Preventive Neem Spray", "qty": 2.5, "unit": "IPM units", "benchmark_cost": 1200.0},
        "irrigation_cycles": 20,
        "kc_mid": 1.05,
        "activity_offsets": [
            (-10, "Raised Bed Land Preparation", "Land Preparation", "High", "Avoid waterlogging; prepare 15 cm raised beds.", "DOGR / UASB Onion Guide"),
            (0, "Transplanting 45-Day Seedlings", "Sowing", "High", "Transplant at 15×10 cm spacing.", "DOGR / UASB Onion Guide"),
            (30, "Weeding & Sulphur/Potash Split", "Nutrient Management", "High", "Apply split nutrients to improve bulb size and storage life.", "DOGR / UASB Onion Guide"),
            (105, "Stop Irrigation & Neck-Fall Harvest Prep", "Harvest Preparation", "High", "Withhold water 10 days before harvest and cure bulbs in shade.", "DOGR / UASB Onion Guide"),
        ],
    },
}

# Verified Benchmark Unit Prices (Karnataka RSK / PACS / KSAMB reference)
BENCHMARK_UNIT_PRICES = {
    "urea_per_kg": 6.0,         # ~₹266.50 per 45 kg subsidized bag
    "dap_per_kg": 27.0,         # ~₹1,350 per 50 kg bag
    "mop_per_kg": 34.0,         # ~₹1,700 per 50 kg bag
    "fym_per_tonne": 1200.0,
    "vermicompost_per_kg": 8.0,
    "neem_cake_per_kg": 22.0,
    "jeevamrutha_per_litre": 3.0,
    "labour_per_day": 450.0,
    "machinery_per_hour": 850.0,
    "irrigation_per_cycle": 180.0,  # pump electricity/maintenance benchmark per cycle
}


def get_crop_profile(crop_name):
    """Matches crop_name case-insensitively to CROP_AGRONOMIC_PROFILES."""
    if not crop_name:
        return None, None
    key_lower = crop_name.strip().lower()
    for k, v in CROP_AGRONOMIC_PROFILES.items():
        if k.lower() == key_lower or k.lower() in key_lower or key_lower in v["display_name"].lower():
            return k, v
    return None, None
