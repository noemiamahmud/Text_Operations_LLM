from openai import OpenAI
import os
import json
import re

print("\n### DON'T FORGET TO START LLAMA.CPP SERVER ###")


#For peer reviewer: I am doing this project the local route with the mistral-7b-instruct-v0.2.Q4_K_M model
client = OpenAI(base_url="http://localhost:8080/v1", api_key="not-needed")
MODEL = "local" 

#loading the template prompt files
with open("_summarize.txt") as f:
    summarize_prompt = f.read()
with open("_classify.txt") as f:
    classify_prompt = f.read()
with open("_extract.txt") as f:
    extract_prompt = f.read()
with open("_translate.txt") as f:
    translate_prompt = f.read()


#using this as a test when i summarize 
sample_text = """
Alysa Liu (born August 8, 2005) is an American figure skater. She is the 2026 Winter Olympic champion
in both women's singles and in the team event, the 2025 World champion, the 2022 World bronze medalist,
the 2025–26 Grand Prix Final champion, a two-time Grand Prix medalist, a four-time Challenger Series 
champion, and a two-time U.S. national champion.
"""

sample_text_to_translate = """ 
Alysa Liu (nacida el 8 de agosto de 2005) es una patinadora artística estadounidense. 
Es campeona olímpica de invierno de 2026, tanto en individual femenino como por equipos,
campeona mundial de 2025, medallista de bronce mundial de 2022, campeona de la final del 
Gran Premio 2025-26, dos veces medallista del Gran Premio, cuatro veces campeona de la Serie 
Challenger y dos veces campeona nacional de Estados Unidos.
"""

#calls the LLM
def call_llm(prompt, temperature=0.2):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature
    )
    return response.choices[0].message.content

#get the user input and then have it end with an empty line
def get_input(prompt_text):
    print(prompt_text)
    lines = []
    while True:
        line = input("> ")
        if line == "":
            break
        lines.append(line)
    return "\n".join(lines).strip()

#extracting the category from the response given, based on how it is liekly a messy paragraph 
def parse_category(response, valid_categories):
    response = response.strip()
    #if it matches right away 
    for c in valid_categories:
        if response.lower() == c.lower():
            return c
    #for case sensitive matches 
    for c in valid_categories:
        if c.lower() in response.lower():
            return c
    return "Unknown"

#extract JSON from LLM response 
def parse_json_response(response):
    response = response.strip()
    #direct parsing
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        pass
    #Remove markdown code block wrapper if present
    match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', response)
    if match:
        candidate = match.group(1).strip()
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    match = re.search(r'\{[\s\S]*\}', response)
    if match:
        return json.loads(match.group(0))

    raise ValueError("There was an error parsing JSON")


# --- OPERATION 1: Summarize ---
# TODO: Fill in the prompt template with sample_text and length="1-2"
# prompt = summarize_prompt.format(...)
# TODO: Call the LLM
# response = client.chat.completions.create(...)
# TODO: Get the summary from response
# summary = ...
# print(f"SUMMARY:\n{summary}\n")
def summarize():
    text = get_input("Enter text (end with empty line):")
    if not text:
        print("No text provided.\n")
        return
    length = input("Summary length (sentence/paragraph/bullets): ").strip()
    if not length:
        length = "2-3"
    prompt = summarize_prompt.format(text=text, length=length)
    response = call_llm(prompt, temperature=0.2)
    summary = response.strip()
    print(f"\nSUMMARY:\n{summary}\n")


# --- OPERATION 2: Classify ---
#input("\nOPERATION 2: Classify, press ENTER...")
#categories = "- Technology\n- Sports\n- Politics\n- Entertainment"
# TODO: Fill in the classify prompt template
# TODO: Call the LLM and get the category
# print(f"CATEGORY: {category}\n")

def classify():
    categories_str = input("Enter Categories, comma separated: ").strip()
    if not categories_str:
        print("No categories provided.\n")
        return
    valid_categories = [c.strip() for c in categories_str.split(",") if c.strip()]
    if len(valid_categories) == 0:
        print("Make sure to separate categroies with a comma.\n")
        return

    text = get_input("Enter text (end with empty line):")
    if not text:
        print("No text provided.\n")
        return
    categories_block = "\n".join(f"- {cat}" for cat in valid_categories)

    prompt = classify_prompt.format(categories=categories_block, text=text)
    #call the LLM
    raw = call_llm(prompt, temperature=0.0)
    category = parse_category(raw, valid_categories)
    #print out the category 
    print(f"\nCLASSIFICATION: {category}\n")

# --- OPERATION 3: Extract ---
#input("\nOPERATION 3: Extract, press ENTER...")
#fields = "- company_name\n- ceo_name\n- product_name\n- event_date\n- event_location"
# TODO: Fill in the extract prompt template
# TODO: Call the LLM and get the extracted JSON
# print(f"EXTRACTED:\n{extracted}\n")

def extract():
    fields_str = input("Please provide Fields to extract, comma separated: ").strip()
    if not fields_str:
        print("No fields provided.\n")
        return

    fields = [f.strip() for f in fields_str.split(",") if f.strip()]
    if len(fields) == 0:
        print("No valid fields provided.\n")
        return

    text = get_input("Enter text (and then end with empty line):")
    if not text:
        print("No text provided.\n")
        return

    fields_block = "\n".join(f"- {field}" for field in fields)

    prompt = extract_prompt.format(fields=fields_block, text=text)

    raw = call_llm(prompt, temperature=0.0)

    #parsing JSON
    try:
        extracted = parse_json_response(raw)
    except Exception:
        print("\nError: Could not parse JSON.")
        print(raw)
        print()
        return

    print("\nEXTRACTED:")
    print(json.dumps(extracted, indent=2))
    print()

# --- OPERATION: Translate (Spanish to English)---
def translate():
    text = get_input("Enter text in Spanish Language(end with empty line)| Ingresar texto en idioma español (terminar con línea vacía) :")
    if not text:
        print("No text provided. No se proporcionó texto.\n")
        return
    prompt = translate_prompt.format(text=text)
    response = call_llm(prompt, temperature=0.2)
    translation = response.strip()
    print(f"\nTRANSLATION:\n{translation}\n")


def main():
    print("\nTEXT OPERATIONS TOOLKIT")
    print("=======================")
    print("Operations: summarize, classify, extract, translate quit\n")

    while True:
        operation = input("Operation: ").strip().lower()
        if operation in ["quit", "exit", "q"]:
            print("See Ya Next Time!")
            break
        elif operation == "summarize":
            summarize()

        elif operation == "classify":
            classify()

        elif operation == "extract":
            extract()

        elif operation == "translate":
            translate()

        else:
            print("Unknown operation\n")


if __name__ == "__main__":
    main()


print("### END OF SCRIPT ###")
