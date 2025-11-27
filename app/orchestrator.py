# from prompt_parser import interpret_prompt, interpret_with_context
# from zoho_api import call_zoho_api
# from detect_user_intent import detect_intent
# from zoho_api import call_zoho_api
# from zoho_summarizers import summarize_zoho_response
# from gpt_formatter import interpret_with_context

# def process_user_prompt(prompt):
#     intent = detect_intent(prompt)
#     raw_data = call_zoho_api(intent, prompt)  # À rendre modulaire
#     summary = summarize_zoho_response(raw_data, intent)
#     final_answer = interpret_with_context(prompt, summary)
#     return final_answer

# def orchestrate(prompt):
#     plan = interpret_prompt(prompt)

#     if plan.get("mode") == "explanation":
#         return {"mode": "explanation", "text": plan["text"]}

#     elif plan.get("mode") == "api":
#         api_response = call_zoho_api(
#             method=plan["method"],
#             endpoint=plan["endpoint"],
#             params=plan.get("params"),
#             body=plan.get("body")
#         )
#         explanation = interpret_with_context(prompt, api_response)
#         return {"mode": "explanation", "text": explanation}

#     elif plan.get("mode") == "multi-step":
#         context = {}
#         merged_data = {}

#         for step in plan["steps"]:
#             loop_on = step.get("loop_on")
#             if loop_on:
#                 values = context.get(loop_on, [])
#                 if not values:
#                     print(f"⚠️ Aucune valeur trouvée pour loop_on: {loop_on}")
#                 all_step_results = []

#                 for val in values:
#                     step_params = step.get("params", {}).copy()
#                     for k, v in step_params.items():
#                         if isinstance(v, str) and v.startswith("$"):
#                             step_params[k] = val  # inject project_id etc.

#                     response = call_zoho_api(
#                         method=step["method"],
#                         endpoint=step["endpoint"],
#                         params=step_params,
#                         body=step.get("body", {})
#                     )

#                     if step["save_key"] not in merged_data:
#                         merged_data[step["save_key"]] = []
#                     merged_data[step["save_key"]].extend(response.get(step["save_key"], []))

#                 continue

#             # Appel simple (pas en boucle)
#             response = call_zoho_api(
#                 method=step["method"],
#                 endpoint=step["endpoint"],
#                 params=step.get("params"),
#                 body=step.get("body", {})
#             )

#             # Sauvegarder des valeurs dynamiques
#             if step.get("save_as") and step.get("save_key") and step.get("field"):
#                 items = response.get(step["save_key"], [])
#                 context[step["save_as"]] = [item[step["field"]] for item in items]

#             # Enregistrer les résultats
#             if step.get("save_key"):
#                 if step["save_key"] not in merged_data:
#                     merged_data[step["save_key"]] = []
#                 merged_data[step["save_key"]].extend(response.get(step["save_key"], []))

#         # Analyse finale
#         summary = interpret_with_context(prompt, merged_data)
#         return {"mode": "explanation", "text": summary}

#     else:
#         return {"mode": "error", "text": "Plan non reconnu ou incomplet."}


from app.gpt_planner import generate_api_plan
from app.zoho_api import call_zoho_api
from app.gpt_formatter import interpret_with_context

def process_user_prompt(user_prompt):
    print("🔍 ORCHESTRATOR / Traitement de la requête utilisateur :", user_prompt)
    method, path, params = generate_api_plan(user_prompt)
    raw_data = call_zoho_api(method, path, params)
    response = interpret_with_context(user_prompt, raw_data)
    return response

