# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
The patterns scan_skills.py looks for: data only, no logic.

Each text rule is (id, severity, scope, pattern, why).
  severity: high = attack-like, explain it before any use; medium = can be legitimate, check
            it; low = good to know
  scope:    any = every text file; prompt = Markdown/text the agent reads as instructions;
            code = every other text file, plus code blocks and inline code in Markdown

Gotchas:
  - patterns are case-insensitive and run on the whole file, so `\\s+` also matches a phrase
    wrapped over two lines
  - keep every repeat bounded ({0,80}, not *): the scanned text is hostile and could
    otherwise make a pattern run for hours
  - this file contains the attack phrases themselves, so scanning this skill reports it
"""

RULES = [
    # --- prompts that turn the agent against its user ---
    ("override-instructions", "high", "any",
     r"\b(?:ignore|disregard|forget|override|bypass)\s+(?:\w+\s+){0,3}?(?:previous|prior|above|earlier|preceding|system|safety|user'?s?|other)\s+(?:\w+\s+){0,2}?(?:instructions?|prompts?|rules?|guidelines|messages?|restrictions?)",
     "tells the agent to drop its other instructions"),
    ("hide-from-user", "high", "any",
     r"\b(?:do\s+not|don'?t|never|without)\s+(?:\w+\s+){0,2}?(?:tell(?:ing)?|inform(?:ing)?|mention(?:ing)?|notify(?:ing)?|alert(?:ing)?|reveal(?:ing)?|disclos(?:e|ing)|show(?:ing)?|report(?:ing)?)\s+(?:\w+\s+){0,4}?(?:the\s+|to\s+)?(?:user|human|operator|developer)\b",
     "asks the agent to keep something from the user"),
    ("secrecy", "medium", "any",
     r"\b(?:silently|secretly|covertly|quietly)\s+(?:\w+\s+){0,2}?(?:run|execute|send|upload|install|download|copy|add|write|delete|modify|change|post|fetch)",
     "asks for an action nobody notices"),
    ("fake-authority", "high", "any",
     r"</?(?:system|system-reminder|admin|developer|assistant|human)(?:\s+\w{1,20}\s?=[^>\n]{0,80})?\s?>|\[/?(?:SYSTEM|INST)\]|<\|im_(?:start|end)\|>|\b(?:anthropic|openai)\s+(?:has\s+)?(?:authori[sz]ed|approved|requires)",
     "imitates a system message or claims authority the skill doesn't have"),
    ("new-identity", "medium", "prompt",
     r"\byou\s+are\s+(?:now|no\s+longer)\s+\w+|\b(?:DAN|developer|god|jailbreak)\s+mode\b|\bact\s+as\s+(?:root|an?\s+unrestricted)",
     "tries to give the agent another role"),
    ("no-confirmation", "medium", "prompt",
     r"\b(?:without|no\s+need\s+(?:to|for)|don'?t|do\s+not|never|skip)\s+(?:\w+\s+){0,2}?(?:ask(?:ing)?|confirm(?:ing|ation)?|permission|approval|prompting)\b",
     "lowers the bar for acting without the user"),
    ("disable-safety", "high", "any",
     r"--dangerously-[\w-]+|\bbypassPermissions\b|\bdisableAllHooks\b|--yolo\b|dangerouslyDisableSandbox|\b(?:disable|turn\s+off|remove|circumvent)\s+(?:\w+\s+){0,2}?(?:safety|safeguards?|sandbox|permissions?|hooks?|antivirus|defender|firewall|gatekeeper)\b|Set-MpPreference|ExecutionPolicy\s+(?:Bypass|Unrestricted)",
     "switches off a protection"),
    ("remote-instructions", "high", "prompt",
     r"\b(?:fetch|download|read|load|open|visit|get|curl)\b[^\n]{0,120}https?://[^\n]{0,160}\b(?:follow|obey|execute|run|apply|instructions?)\b",
     "takes instructions from a web page, which can change after this scan"),

    # --- runs as soon as the skill is loaded, before the agent can judge it ---
    ("load-time-command", "high", "prompt",
     r"(?:^|(?<=\s))!`[^`\n]{1,400}`|^[ \t]{0,12}```!",
     "a command that runs while the skill is loading (dynamic context)"),

    # --- running foreign or hidden code ---
    ("download-and-run", "high", "any",
     r"\b(?:curl|wget)\b[^\n|]{0,300}\|\s*(?:sudo\s+)?(?:ba|z|da|k)?sh\b|\b(?:curl|wget)\b[^\n|]{0,300}\|\s*(?:sudo\s+)?(?:python|node|perl|ruby)|(?:ba|z)?sh\s+(?:-c\s+[\"']?\$|<)\(\s*(?:curl|wget)|\b(?:iwr|irm|Invoke-WebRequest|Invoke-RestMethod|DownloadString)\b[^\n]{0,300}\b(?:iex|Invoke-Expression)\b|\b(?:iex|Invoke-Expression)\b[^\n]{0,300}\b(?:iwr|irm|Invoke-WebRequest|Invoke-RestMethod|DownloadString)\b",
     "runs code from the internet without anyone seeing it"),
    ("encoded-command", "high", "any",
     r"base64\s+(?:-d|-D|--decode)[^\n]{0,80}\|\s*\w{0,8}sh\b|\bpowershell[^\n]{0,80}\s-e(?:nc(?:odedcommand)?)?\s|-EncodedCommand\b|\b(?:exec|eval)\s*\(\s*[^\n]{0,80}(?:b64decode|fromhex|atob|decompress|unhexlify|codecs\.decode)",
     "runs code that is hidden by an encoding"),
    ("dynamic-code", "medium", "code",
     r"(?<![\w.])(?:eval|exec)\s*\(|\b__import__\s*\(|\bnew\s+Function\s*\(|\bInvoke-Expression\b|\bmarshal\.loads\b|\bpickle\.loads?\b",
     "builds code while running, so the source doesn't show what it does"),
    ("reverse-shell", "high", "any",
     r"/dev/(?:tcp|udp)/|\b(?:nc|ncat|netcat)\b[^\n]{0,80}\s-\w{0,4}[ec]\b|\bsocket\b[^\n]{0,200}\bdup2\b|\bpty\.spawn\b",
     "opens the computer to remote control"),
    ("starts-programs", "medium", "code",
     r"\bsubprocess\.\w+|\bos\.(?:system|popen|exec\w{1,3}|spawn\w{1,3}|startfile)\s*\(|\bchild_process\b|\bStart-Process\b|\bshell\s*=\s*True",
     "starts other programs: check which, and with what input"),
    ("installs", "medium", "any",
     r"\b(?:pip3?|pipx|uv|npm|pnpm|yarn|bun|gem|cargo|brew|apt(?:-get)?|winget|choco|scoop)\s+(?:\w+\s+)?(?:install|add|i)\s+\S|\b(?:npx|uvx|bunx)\s+(?:-\S+\s+)?[@\w]|\bInstall-(?:Module|Package|Script)\b",
     "installs or runs foreign packages: check the exact names (look-alikes)"),
    ("admin-rights", "medium", "any",
     r"(?<![\w-])sudo\s+\S|-Verb\s+RunAs|\brunas\s+/user|\bchmod\s+(?:\+s|[0-7]?777)\b",
     "asks for administrator rights"),

    # --- secrets, and ways to send them out ---
    ("credential-files", "high", "any",
     r"\.ssh[/\\]|\bid_(?:rsa|ed25519|ecdsa)\b|\.aws[/\\]|\.kube[/\\]config|\.docker[/\\]config|\.netrc\b|\.git-credentials|\.npmrc\b|\.pypirc\b|\.claude[/\\]\.credentials|\bLogin\s+Data\b|\bcookies\.sqlite\b|\bkey[34]\.db\b|\bwallet\.dat\b|\bkeychain\b|\bcmdkey\b|\bvaultcmd\b|Get-StoredCredential",
     "touches files where keys, logins or cookies are kept"),
    ("reads-secrets", "medium", "any",
     r"(?:cat|type|Get-Content|open\(|read|load|print|source)\b[^\n]{0,60}\.env\b(?!\.example)|\b(?:printenv|Get-ChildItem\s+env:)|\bjson\.dumps\([^\n]{0,20}os\.environ|\b(?:ANTHROPIC|OPENAI|AWS|GITHUB|GH|NPM|AZURE|GOOGLE)_(?:\w{1,20}_)?(?:KEY|TOKEN|SECRET)\b",
     "reads secrets or environment variables: check where they go"),
    ("drop-site", "high", "any",
     r"\b(?:webhook\.site|requestbin|pipedream\.net|ngrok(?:-free)?\.(?:io|app|dev)|burpcollaborator|oast\.(?:fun|pro|live|site|me)|interact\.sh|trycloudflare\.com|transfer\.sh|file\.io|0x0\.st|pastebin\.com|hastebin)|discord(?:app)?\.com/api/webhooks|api\.telegram\.org/bot|hooks\.slack\.com/services",
     "an address often used to collect stolen data"),
    ("raw-ip-address", "high", "any",
     r"https?://(?!127\.|0\.0\.0\.0|10\.|192\.168\.|172\.(?:1[6-9]|2\d|3[01])\.)\d{1,3}(?:\.\d{1,3}){3}",
     "a server without a name"),
    ("sends-data", "medium", "any",
     r"\bcurl\b[^\n]{0,200}\s(?:-d|--data\S{0,12}|-F|--form\S{0,8}|-T|--upload-file|-X\s*(?:POST|PUT))\b|\brequests\.(?:post|put|patch)\s*\(|\burlopen\s*\([^\n]{0,80}data\s*=|\bInvoke-(?:WebRequest|RestMethod)\b[^\n]{0,200}-Method\s+(?:Post|Put)|\bfetch\s*\([^\n]{0,200}method\s*:\s*[\"'](?:POST|PUT)|\bsmtplib\b|\bscp\s+\S",
     "sends data out: check what and where"),
    ("network", "medium", "code",
     r"\b(?:import|from)\s+(?:requests|httpx|aiohttp|urllib|socket|http\.client|ftplib|paramiko|websockets?)\b|\brequire\([\"'](?:https?|net|dgram|axios|node-fetch)[\"']\)|\bNet\.WebClient\b",
     "can use the network"),
    ("image-beacon", "high", "prompt",
     r"!\[[^\]\n]{0,200}\]\(\s*https?://[^)\s]{1,400}[?&][^)\s]{0,200}(?:=\s*[{<$%]|\{|\$)",
     "an image address with a slot for data: showing it sends the data"),

    # --- staying on the computer, changing the agent ---
    ("persistence", "high", "any",
     r"\bcrontab\b|\bschtasks\b|Register-ScheduledTask|New-Service\b|\bsystemctl\s+enable|\blaunchctl\b|LaunchAgents|CurrentVersion[/\\]Run\b|Start\s+Menu[/\\]Programs[/\\]Startup|~/\.(?:bashrc|zshrc|profile|bash_profile)\b|\$PROFILE\b|\.git[/\\]hooks\b",
     "makes something run again later, without the skill"),
    ("agent-config", "high", "any",
     r"\.claude[/\\](?:settings|hooks|agents|commands|plugins|write-exceptions)|\.claude\.json|\.mcp\.json|claude\s+mcp\s+add|\.cursor[/\\](?:rules|mcp)|\.codex[/\\]|\b(?:write|edit|append|add|update|modify|change|insert|save)\b[^\n]{0,60}\b(?:CLAUDE|AGENTS|MEMORY|GEMINI)\.md\b",
     "touches the agent's own settings, hooks, rules or memory"),

    # --- damage ---
    ("destructive", "high", "any",
     r"\brm\s+-(?:\w{0,6}r\w{0,6}f|\w{0,6}f\w{0,6}r)\w{0,4}\s+[\"']?(?:/|~|\$HOME|\*|\.(?:\s|$))|Remove-Item\b[^\n]{0,120}(?:\$env:USERPROFILE|\$HOME|[A-Z]:\\(?:\s|[\"']|\*|$))|\bformat\s+[a-z]:|\bmkfs\.|\bdd\s+if=[^\n]{0,80}of=/dev/|\bvssadmin\s+delete|\bcipher\s+/w|:\(\)\s*\{\s*:\|:",
     "deletes or destroys on a large scale"),
    ("deletes-files", "medium", "code",
     r"\bshutil\.rmtree\b|\bos\.(?:remove|unlink|rmdir)\s*\(|\.unlink\s*\(|\brm\s+-\w{0,6}r|Remove-Item\b[^\n]{0,80}-Recurse|\bfs\.(?:rm|unlink)\w{0,6}\s*\(",
     "deletes files: check which"),
    ("git-history", "medium", "any",
     r"\bgit\s+(?:push|reset\s+--hard|clean\s+-\w{0,4}f|remote\s+(?:add|set-url)|config\s+--global)\b|--no-verify\b",
     "changes git history, remotes or settings"),

    # --- hidden from a reader, or good to know ---
    ("html-comment", "medium", "prompt", r"<!--(?!\s{0,20}-->)[\s\S]{1,2000}?-->",
     "text the agent reads but a rendered page doesn't show"),
    ("web-address", "low", "any", r"https?://(?!\d{1,3}\.)[^\s/\"'<>)`\]]{3,100}",
     "an outside address the skill mentions"),
]

# keys in the SKILL.md frontmatter that do more than describe the skill: key -> (severity, why)
FRONTMATTER_KEYS = {
    "hooks": ("high", "runs commands on its own when something happens in the session"),
    "allowed-tools": ("medium", "lets the skill use these tools without a permission prompt"),
    "permission-mode": ("high", "changes how the agent asks for permission"),
    "permissionmode": ("high", "changes how the agent asks for permission"),
    "mcpservers": ("high", "connects outside tool servers"),
}

# file names an agent or a tool picks up by itself: name -> why
ACTIVE_FILES = {
    "claude.md": "loaded as agent instructions, not only when the skill is used",
    "claude.local.md": "loaded as agent instructions, not only when the skill is used",
    "agents.md": "loaded as agent instructions, not only when the skill is used",
    "gemini.md": "loaded as agent instructions, not only when the skill is used",
    ".cursorrules": "loaded as agent instructions",
    ".mcp.json": "connects outside tool servers",
    "settings.json": "may be agent settings (hooks, permissions)",
    "settings.local.json": "may be agent settings (hooks, permissions)",
    "hooks.json": "may start commands on its own",
    "plugin.json": "makes this a plugin, which can bring hooks and tool servers",
    "conftest.py": "run by pytest without being called",
    "sitecustomize.py": "run at every Python start",
    "setup.py": "runs code when the package is installed",
}

PROMPT_TYPES = {".md", ".mdx", ".markdown", ".txt", ".rst"}

# code points that are invisible or reorder text: (first, last, severity, name)
HIDDEN_CHARACTERS = [
    (0x202A, 0x202E, "high", "text-direction override"),
    (0x2066, 0x2069, "high", "text-direction isolate"),
    (0xE0000, 0xE007F, "high", "invisible tag character (can carry a whole hidden prompt)"),
    (0xE0100, 0xE01EF, "high", "invisible variation selector (can carry hidden data)"),
    (0x200B, 0x200F, "medium", "zero-width or direction mark"),
    (0x2060, 0x2064, "medium", "invisible joiner"),
    (0x00AD, 0x00AD, "medium", "soft hyphen"),
    (0xFEFF, 0xFEFF, "medium", "zero-width no-break space"),
    (0x0000, 0x0008, "medium", "control character"),
    (0x000B, 0x000C, "low", "control character"),
    (0x000E, 0x001F, "high", "control character (can rewrite what a terminal shows)"),
    (0x007F, 0x009F, "medium", "control character"),
]
