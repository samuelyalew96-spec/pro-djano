import os
import json
import re
from google import genai
from google.genai import types


SYSTEM = (
    'You translate network requests into Cisco IOS commands. '
    'Use full command and interface names. Configuration lists must start '
    'with the needed interface or vlan line. Never add conf t, end, reload, '
    'erase or write. If unsure, return an empty list and explain.'
)


def redact(text):
    pattern = r'(?i)(password|secret|community|key)( +[0-9])? +[^ ]+'
    return re.sub(pattern, lambda m: m.group(1) + ' <redacted>', text)


def propose(request_text):
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        prompt = request_text.lower()
        if 'interface' in prompt:
            commands = ['show interfaces status']
        elif 'route' in prompt:
            commands = ['show ip route']
        elif 'version' in prompt:
            commands = ['show version']
        else:
            commands = ['show ip interface brief']
        return commands, 'Local read-only fallback proposal'

    proposal = types.FunctionDeclaration(
        name='propose_commands',
        description='Propose commands for validation. Nothing is executed here.',
        parameters={
            'type': 'OBJECT',
            'properties': {
                'commands': {'type': 'ARRAY', 'items': {'type': 'STRING'}},
                'explanation': {'type': 'STRING'},
            },
            'required': ['commands', 'explanation'],
        },
    )
    client = genai.Client(api_key=key)
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        temperature=0,
        tools=[types.Tool(function_declarations=[proposal])],
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode='ANY',
                allowed_function_names=['propose_commands'],
            )
        ),
    )
    response = client.models.generate_content(
        model=os.environ.get('GEMINI_MODEL', 'gemini-2.5-flash'),
        contents=redact(request_text),
        config=config,
    )
    if not response.function_calls:
        return [], 'The model returned no proposal'
    args = response.function_calls[0].args
    return list(args.get('commands', [])), args.get('explanation', '')

class NetMindAgent:
    def __init__(self):
        key = os.environ.get('GEMINI_API_KEY')
        self.client = genai.Client(api_key=key) if key else None
        self.model = os.environ.get('GEMINI_MODEL', 'gemini-2.5-flash')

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

    def propose(self, prompt):
        return propose(prompt)

    def summarize_cli_output(self, prompt, cmd, out):
        if not self.client:
            return f'Executed {cmd} successfully. Review the raw CLI output below.'
        return self.client.models.generate_content(
            model=self.model,
            contents=f'Summarize output for {cmd}:\n{out}'
        ).text
