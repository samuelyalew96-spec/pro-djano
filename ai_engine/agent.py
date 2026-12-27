import os
import json
from google import genai
from google.genai import types

class NetMindAgent:
    def __init__(self):
        key = os.environ.get('GEMINI_API_KEY')
        self.client = genai.Client(api_key=key) if key else None
        self.model = 'gemini-2.5-flash'

    def translate_intent_to_cli(self, prompt, vendor='cisco_ios'):
        if not self.client:
            p = prompt.lower()
            if 'interface' in p or 'ip' in p:
                cmd = 'show ip interface brief' if vendor == 'cisco_ios' else 'display ip interface brief'
            elif 'route' in p:
                cmd = 'show ip route' if vendor == 'cisco_ios' else 'display ip routing-table'
            elif 'version' in p:
                cmd = 'show version' if vendor == 'cisco_ios' else 'display version'
            else:
                cmd = 'show running-config' if vendor == 'cisco_ios' else 'display current-configuration'
            return {'command': cmd, 'reasoning': 'Local fallback mapper (set GEMINI_API_KEY for Gemini LLM).'}

        res = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=f'Translate to ONE read-only CLI command for {vendor}. Return JSON with command and reasoning.',
                response_mime_type='application/json'
            )
        )
        return json.loads(res.text)

    def summarize_cli_output(self, prompt, cmd, out):
        if not self.client:
            return f'Executed {cmd} successfully. Review the raw CLI output below.'
        return self.client.models.generate_content(
            model=self.model,
            contents=f'Summarize output for {cmd}:\n{out}'
        ).text
