#!/usr/bin/env python3
"""Optional OpenCode host adapter. Run only inside an operator-isolated trial."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    root=Path(os.environ['SPA_WORKSPACE']).resolve()
    skill=Path(os.environ['SPA_SKILL_DIR']).resolve()
    prompt=Path(os.environ['SPA_PROMPT_FILE']).resolve()
    task=Path(os.environ['SPA_TASK_FILE']).resolve()
    if skill!=root/'.opencode'/'skills'/'skill-prompt-architect' or not prompt.is_relative_to(root):
        raise ValueError('OpenCode adapter requires a staged project skill and relative prompt destination')
    settings=json.loads(Path(os.environ['SPA_SETTINGS_FILE']).read_text(encoding='utf-8'))
    config=settings['opencode']
    model=config['model']
    if not isinstance(model,str) or '/' not in model or model.startswith('-'):
        raise ValueError('expected provider/model')
    executable=shutil.which(config.get('executable','opencode'))
    if not executable:
        return 127
    if os.name=='nt' and Path(executable).suffix.lower()!='.exe':
        raise ValueError('use native executable, not a shell wrapper')
    # Verify the actual configured host version rather than silently using another one.
    version=subprocess.run([executable,'--version'],cwd=root,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=15)
    if version.returncode or version.stdout.strip()!=config['version']:
        raise ValueError('host version mismatch')
    standalone=config.get('standalone',False)
    if type(standalone) is not bool:
        raise ValueError('standalone must be boolean')
    mode=os.environ['SPA_MODE']
    if mode not in ('Light','Full'):
        raise ValueError('invalid mode')
    message=(f'Use the project-local skill-prompt-architect in {mode} mode. '
             'Follow the attached evaluation task, treating it as the task to be evaluated. '
             'Save the exact generated Master Prompt in '
             f'{prompt.relative_to(root).as_posix()} before any explicitly requested downstream execution. '
             'Do not access other trial directories, modify the installed skill, or change persistent memory. '
             'Do not execute the task unless the evaluation task explicitly requests it.')
    command=[executable,'run','--model',model,'--format','json','--file',str(task)]
    if standalone: command.append('--standalone')
    command.append(message)
    # No --auto, --continue or session reuse. Inherited stdout/stderr are hashed by the runner.
    # Do not guess JSON event schemas or infer token counts from text. A version-specific trusted
    # adapter can supply actual usage and traces through the optional telemetry contract instead.
    completed=subprocess.run(command,cwd=root,stdin=subprocess.DEVNULL,shell=False)
    return completed.returncode


if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired):
        print('OpenCode adapter rejected configuration or host invocation.',file=sys.stderr)
        sys.exit(2)
