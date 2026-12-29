v26 developer tests (not needed to run the website).
Needs: pip install playwright && playwright install chromium; node 20+.
Paths inside the scripts point to /tmp/g26 (site) and /tmp/pxy (proxy folder) - edit them for your machine.
t1.py = caption engine tests against a MOCK Groq (mock.py). t2.py = image engine tests against the Worker + MOCK Pixazo (see proxy ZIP: serve.mjs).
No real Groq/Pixazo calls are made by these tests.
