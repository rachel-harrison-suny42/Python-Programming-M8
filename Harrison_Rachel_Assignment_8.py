#Rachel Harrison
#Python Programming I - Module 8
#Assignment 8 - Analyzing and Visualizing Data with Python Tools

# In this assignment, we look at how Magic: The Gathering cards have changed over time from 1993 to the present in terms of combined mana cost, power, toughness, and flavor text/oracle text complexity


#Per the assignment instructions:
#Begin by selecting a dataset that interests you,  Once you have chosen your dataset, use pandas to load it into Python. Explore its structure, noting how many rows and columns it has, what kinds of variables are present, and whether there are missing or inconsistent values.

# Assignment Requirements:

# 1 -Importing a dataset from a CSV, Excel file, or API and loading it into a pandas DataFrame.
# Requirement fulfilled on line(s): 39-181

# 2 - Cleaning steps such as handling missing values, correcting data types, or removing duplicates.
# Requirement fulfilled on line(s): 182-205

# 3 - Filtering and grouping operations to narrow the dataset and uncover patterns.
# Requirement fulfilled on line(s): 182-193

# 4 - At least two summary statistics, such as averages, counts, or totals, that support an analysis question.
# Requirement fulfilled on line(s): 208-222

# 5 - At least two visualizations created with matplotlib or seaborn, such as a bar chart, line graph, histogram, or scatter plot, with appropriate labels and titles.
# Requirement fulfilled on line(s):  224-258

#####  PROGRAM BEGINS  #####

import requests  
import json           #for handling data returned from api
import csv            #for making json blobs more human readable
import pandas as pd   #for importing the csv into dataframe and passing to seaborn
import seaborn as sns #for visualization
import matplotlib.pyplot as plt #to run seaborn
import gzip #to deal with .gz giant json payload

allCardsJSON = "allCards.json" #change this to change name of the json file that will be written
allCardsCSV = "allCards.csv"   #change this to change name of the csv file that will be written

#------------------ INFORMATION RETRIEVAL FROM API-------------------#
def get_default_cards():
    """
    Requests Default Cards bulk list of all Magic: The Gathering cards from Scryfall API.

    Returns:  
       If error or empty, returns empty list.
       If successful, returns list of JSON data card objects.
    """
    #print status to terminal
    print("Requesting Default Cards bulk data metadata of all Magic: The Gathering cards from Scryfall.\n")
    metaUrl = "https://api.scryfall.com/bulk-data/default-cards" #API request url
    
    #Scryfall API requires descriptive user-agent headers (to filter bots+agents)
    reqHeaders = {
        "User-Agent": "RHarrison_SUNYEmpire_Assignment8/1.0",
        "Accept": "application/json"
    }
    
    #Unlike with the sets list, the bulk list is a two-step process:
    
    #STEP 1: Get the current download URL from the bulk-data portal
    metaResponse = requests.get(metaUrl, headers=reqHeaders) #send API request and store to file
    if metaResponse.status_code != 200:
        print(f"Metadata Error: {metaResponse.status_code}") 
        return [] #return an empty list if there is an error of any kind

    metaData = metaResponse.json()
    #debug comment out print("Keys Returned:", metaData.keys())
    downloadUrl = metaData.get("jsonl_download_uri")
    if not downloadUrl:
        print("Error: Could not find download_uri in response.")
        return []

    #STEP 2: Download the full JSON file
    print("Downloading bulk card data (this may take a few seconds)...")
    bulkResponse = requests.get(downloadUrl, headers=reqHeaders)
    if bulkResponse.status_code  != 200:
        print(f"Download Error: {bulkResponse.status_code}")
        return []
    
    #Bulk data is a top level JSON list and is therefore not wrapped in a "data" key (like in M7)
    #Decompress payload if it starts with gzip magic bytes (\x1f\x8b)
    if bulkResponse.content.startswith(b"\x1f\x8b"):
        textData = gzip.decompress(bulkResponse.content).decode("utf-8")
    else:
        textData = bulkResponse.text
    
    allCards = [json.loads(line) for line in textData.splitlines() if line.strip()]   
    print(f"{len(allCards)} cards returned from Scryfall API.")
    return allCards
#----------------------------------------------------------------#
#--------------------PARSING JSON BLOB TO CSV--------------------#
def cards_blob_to_csv(cardsList):
    """
    Takes in the allCards list as a parameter.  Processes the JSON blobs and writes the
    information to a CSV in order to make it human-readable.  Prints error message and 
    returns nothing if list is empty.
    """
    if len(cardsList) == 0:
        print("The list is empty.  No CSV written.")
        return

    #create the allCardsJSON file using built-in JSON module (i.e. write the JSON to disk)
    # "w" indicates write mode
    with open(allCardsJSON, "w", encoding="utf-8") as jsonfile:
        json.dump(cardsList, jsonfile, ensure_ascii=False)
    print(f"JSON Card List data saved to {allCardsJSON}")

    #create a list called rows where each item will be a row in the csv
    rows = []  
    for card in cardsList:
        # Multi-faced cards require special handling to pull text+stats, as they live in
        # "card_faces" (instead of being top level)
        faces = card.get("card_faces", []) #second get term is always the fallback

        manaCost = card.get("mana_cost") #cost is string, so an empty value will go to None
        if manaCost is None and faces:
            #joins all faces with //s, empty str if None
            manaCost = " // ".join(f.get("mana_cost", "") for f in faces) 

        oracleText = card.get("oracle_text") #oracle (rules) is string, so an empty value will go to None
        if oracleText is None and faces:
            #joins all faces with //s, empty str if None
            oracleText = " // ".join(f.get("oracle_text", "") for f in faces)

        flavorText = card.get("flavor_text") #flavor (misc) is string, so an empty value will go to None
        if flavorText is None and faces:
            #joins all faces with //s, empty str if None
            flavorText = " // ".join(f.get("flavor_text", "") for f in faces if f.get("flavor_text"))

        # for two-sided creatures, use front power/toughness if top-level missing/empty
        power = card.get("power")
        if power is None and faces:
            power = faces[0].get("power", "")

        toughness = card.get("toughness")
        if toughness is None and faces:
            toughness = faces[0].get("toughness", "")
        #create a list called rows where each item will be a row in the csv
        row = {
            "Card Name": card.get("name", ""),
            "Set Code": card.get("set", "").upper(),
            "Set Name": card.get("set_name", ""),
            "Set Type": card.get("set_type", ""),
            "Release Date": card.get("released_at", ""),
            "Rarity": card.get("rarity", ""),
            "Digital Only?": card.get("digital", False),
            "CMC":  card.get("cmc", ""),
            "Mana Cost": manaCost or "",
            "Type Line": card.get("type_line", ""),
            "Power": power if power is not None else "",
            "Toughness": toughness if toughness is not None else "",
            "Keyword Count": len(card.get("keywords", [])),
            "Oracle Text": oracleText or "",
            "Flavor Text": flavorText or ""
        }
        rows.append(row)

    #create a list called headers where each item is a column header for the csv
    headers = [
        "Card Name", "Set Code", "Set Name", "Set Type", "Release Date", "Rarity",
        "Digital Only?", "CMC", "Mana Cost", "Type Line", "Power", "Toughness", 
        "Keyword Count", "Oracle Text", "Flavor Text"
    ]

    #create the allCardsCSV file using the built-in CSV module
    with open(allCardsCSV, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Detailed Card Information Written to {allCardsCSV}.")
#-----------------------------------------------------------------------------------#
def plot_card_complexity(csvFileName):
    """
    Takes allCardsCSV as parameter (as local csvFileName, loads it into a pandas DataFrame, 
    cleans number/string fields, aggregates averages per set over time, and plots trends 
    using seaborn.
    """
    try:
        df = pd.read_csv(csvFileName)
    except FileNotFoundError:
        print(f"Error: The file '{csvFileName}' was not found.")
        return
    # 1. Raw Structure Printout
    print(f"Raw Dataset Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    print("\nData Types:\n", df.dtypes)
    print("\nMissing values per column:\n", df.isna().sum())
    
    # 2. Filter to released main playable sets & remove spoilers, showcases/variants, & tokens
    df["Release Date"] =pd.to_datetime(df["Release Date"], errors="coerce")
    df = df[
        (df["Set Type"].isin(["core", "expansion"])) &
        (df["Release Date"] <= pd.Timestamp.today())
    ].copy()
    df = df.drop_duplicates(subset=["Set Code", "Card Name"])

    # 3. Clean data types
    df["CMC"] = pd.to_numeric(df["CMC"], errors = "coerce")
    df["Power"] = pd.to_numeric(df["Power"], errors = "coerce")
    df["Toughness"] = pd.to_numeric(df["Toughness"], errors = "coerce")

    # Word count for flavor text & oracle text (NaN -> 0 words)
    df["Flavor Word Count"] = df["Flavor Text"].fillna("").str.split().str.len()
    df["Oracle Word Count"] = df["Oracle Text"].fillna("").str.split().str.len()


    # 4. Calc stats per set using earliest release date per set
    setStats = df.groupby("Set Code", as_index=False).agg(
        releaseDate=("Release Date", "min"),
        cardCount=("Card Name", "count"),
        avgCMC=("CMC", "mean"),
        avgPower=("Power", "mean"),
        avgToughness=("Toughness", "mean"),
        avgFlavorWords=("Flavor Word Count", "mean"),
        avgOracleWords=("Oracle Word Count", "mean"),
    ).sort_values("releaseDate")
    setStats = setStats[setStats["cardCount"] >= 100].copy()

    # 5. Compute 10-set rolling averages to smooth set-to-set noise
    for col in ["avgCMC", "avgPower", "avgToughness", "avgFlavorWords", "avgOracleWords"]:
        setStats[f"{col}Roll"] = setStats[col].rolling(window=10).mean()
        
    # 6. Plot faded raw data + bold rolling trendlines
    sns.set_theme(style="darkgrid")
    fig, axes = plt.subplots(2, 2, figsize=(14, 9), sharex=True)
    fig.suptitle("Magic: The Gathering Complexity & Stat Trends by Set (1993-Present)", fontsize=14)

    # Subplot 1: CMC
    sns.lineplot(data=setStats, x="releaseDate", y="avgCMC", ax=axes[0, 0], alpha=0.25)
    sns.lineplot(data=setStats, x="releaseDate", y="avgCMCRoll", ax=axes[0, 0], linewidth=2, label="10-Set Rolling Avg")
    axes[0, 0].set_title("Average Mana Value (CMC)")
    axes[0, 0].set_ylabel("Mana Value")
    
    # Subplot 2: Power
    sns.lineplot(data=setStats, x="releaseDate", y="avgPower", ax=axes[0, 1], alpha=0.25)
    sns.lineplot(data=setStats, x="releaseDate", y="avgPowerRoll", ax=axes[0, 1], linewidth=2, label="10-Set Rolling Avg")
    axes[0, 1].set_title("Average Creature Power")
    axes[0, 0].set_ylabel("Power")

    # Subplot 3: Toughness
    sns.lineplot(data=setStats, x="releaseDate", y="avgToughness", ax=axes[1, 0], alpha=0.25)
    sns.lineplot(data=setStats, x="releaseDate", y="avgToughnessRoll", ax=axes[1, 0], linewidth=2, label="10-Set Rolling Avg")
    axes[1, 0].set_title("Average Creature Toughness")
    axes[0, 0].set_ylabel("Toughness")

    # Subplot 4: Oracle vs Flavor Text
    sns.lineplot(data=setStats, x="releaseDate", y="avgFlavorWords", ax=axes[1, 1], color="tab:blue", alpha=0.25)
    sns.lineplot(data=setStats, x="releaseDate", y="avgFlavorWordsRoll", ax=axes[1, 1], color="tab:blue", linewidth=2, label="Flavor Text (10-Set Avg)")
    sns.lineplot(data=setStats, x="releaseDate", y="avgOracleWords", ax=axes[1, 1], color="tab:orange", alpha=0.25)
    sns.lineplot(data=setStats, x="releaseDate", y="avgOracleWordsRoll", ax=axes[1, 1], color="tab:orange", linewidth=2, label="Oracle Text (10-Set Avg)")
    axes[1, 1].set_title("Average Word Count: Flavor vs. Oracle Text")
    axes[1, 1].set_xlabel("Release Year")
    axes[1, 1].set_ylabel("Words per Card")
    axes[1, 1].legend()

    plt.tight_layout()
    plt.show()
#----------------------------------------------------------------------------------------#

###-----------------------------------------MAIN-----------------------------------------#
cards = get_default_cards()
cards_blob_to_csv(cards)
plot_card_complexity(allCardsCSV)