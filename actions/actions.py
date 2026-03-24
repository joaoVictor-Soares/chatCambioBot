import requests
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

class ActionConverterMoedas(Action):
    def name(self) -> Text:
        return "action_converter_moedas"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

       # Dicionário de normalização manual (Segurança extra)
        mapeamento = {
            "reais": "BRL", "real": "BRL", "r$": "BRL",
            "dólar": "USD", "dolar": "USD", "usd": "USD", "dolares": "USD",
            "euro": "EUR", "euros": "EUR", "eur": "EUR"
        }

        # Recupera os valores
        origem_raw = (tracker.get_slot("moeda_origem") or "reais").lower().strip()
        destino_raw = (tracker.get_slot("moeda_destino") or "").lower().strip()
        valor = tracker.get_slot("valor")

        # Converte para a sigla da API usando o dicionário ou mantém o original em Upper
        moeda_origem = mapeamento.get(origem_raw, origem_raw).upper()
        moeda_destino = mapeamento.get(destino_raw, destino_raw).upper()

        print(f"Origem: {moeda_origem}, Destino: {moeda_destino}, Valor: {valor}")
        if not moeda_destino:
            dispatcher.utter_message(text="Para qual moeda você deseja converter?")
            return []

        # 2. Configuração da API
        api_key = "e428c4ac88985ae2dbcff6c5"
        url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/{moeda_origem}/{moeda_destino}/{valor}"

        try:
            response = requests.get(url)
            dados = response.json()

            if dados["result"] == "success":
                resultado = dados["conversion_result"]
                taxa = dados["conversion_rate"]
                
                # 3. Resposta para o usuário
                msg = (f"Atualmente, {valor} {moeda_origem} valem **{resultado:.2f} {moeda_destino}**.\n"
                       f"(Taxa de câmbio: 1 {moeda_origem} = {taxa:.4f} {moeda_destino})")
                dispatcher.utter_message(text=msg)
            else:
                dispatcher.utter_message(text="Não consegui encontrar essa cotação. Verifique os nomes das moedas.")

        except Exception as e:
            dispatcher.utter_message(text="Ops, tive um problema ao consultar as taxas agora. Tente novamente em breve.")

        return []