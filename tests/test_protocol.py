import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import dashboard
from adapters.codex import sync


class Protocol(unittest.TestCase):
    def test_pagination_and_private_projection(self):
        # A real child speaking JSON-RPC over a pipe, from an empty environment.
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / "fixture"
            exe.write_text(
                """#!"""
                + sys.executable
                + """
import sys,json,time
for line in sys.stdin:
 m=json.loads(line)
 if 'id' not in m: continue
 result={}
 if m['method']=='thread/list':
  i=m['id']
  result={'nextCursor':'next' if i==2 else None,'data':[{'id':'fixture'+str(i),'cwd':'/test/workspace','updatedAt':int(time.time()),'preview':'PRIVATE_FIXTURE'}]}
 print(json.dumps({'id':m['id'],'result':result}),flush=True)
"""
            )
            exe.chmod(0o755)
            events = []
            sync(events.append, str(exe))
            self.assertEqual([e["session"] for e in events], ["fixture2", "fixture3"])
            self.assertNotIn("PRIVATE_FIXTURE", json.dumps(events))

    def test_adapter_sink_path(self):
        class Example:
            def collect(self, emit):
                emit(
                    dict(
                        v=1,
                        agent="Example",
                        id="e1",
                        session="s",
                        workspace="w",
                        label="Sample",
                        kind="status",
                        state="failed",
                        at=int(time.time()),
                    )
                )

        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            "os.environ", AGENT_DASHBOARD_HOME=tmp
        ):
            self.assertEqual(dashboard.collect(Example()), 1)
            self.assertEqual(dashboard.collect(Example()), 0)
