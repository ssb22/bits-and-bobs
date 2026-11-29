"""
traveline.info fetch next 2 buses for specific stop
(c) Silas S. Brown 2026, License: Apache 2
  (I did say "public domain no warranty" but apparently
  some corporate offices don't trust that.  Apache 2 lets
  them know I don't have a silly patent up my sleeve that
  I'd try to enforce, so their policy might accept it more
  easily if you need to use this at work.  Don't rely on
  Web scraping for anything business-critical though.)

You need to set busStopCode below.  It is different
from the old nexbuses.mobi code, and the method of
finding it on traveline.info may require graphical browsing.

You can then use this either on the command line or as an Alexa skill.

To deploy to your Alexa devices: Go to developer.amazon.com to add
the developer role to your Amazon account, and under "Alexa Skills
Kit" Console use "Create Skill", name it, set model type to "Custom",
hosting type to "Alexa-hosted (Python)", template start from scratch
then under "Interaction Model" choose "JSON Editor" and paste this:

{"interactionModel": { "languageModel": {
     "invocationName": "next bus",
     "intents": [
       {"name": "InputIntent","slots": [],"samples": ["next bus"]},
       {"name": "AMAZON.HelpIntent",  "samples": []},
       {"name": "AMAZON.CancelIntent","samples": []},
       {"name": "AMAZON.StopIntent",  "samples": []}], "types":[]}}}

Save and Build, then under "Code" replace all the content with this
file, Save and Deploy, then under Test enable testing and try saying
"open Next Bus".

If there's an error go back to Code and check under CloudWatch Logs.

If you have Alexa Plus, you MUST say "Alexa, run Next Bus" or
"Alexa, open Next Bus", not just "Alexa, Next Bus" (the latter will
try to use the Alexa Plus public transport function, which might or
might not work).  Even if you set up a Routine in the Alexa app that
maps "next bus" to "run next bus", it works only intermittently,
and sometimes even the instruction "open Next Bus" fails
(tested in UK Alexa Plus trial period for Dot2/3 devices Nov 2026).
"""

busStopCode = "TODO: SET THIS"
import requests, re, time
def _untracked(m):
    # assume clock time means untracked
    mins = int((time.mktime(time.localtime()[:3]+tuple(int(x) for x in m.group().split(':'))+time.localtime()[5:])-time.time())/60)
    return ("untracked "+str(mins)+" minute"+("" if mins==1 else "s")) if 0<=mins<200 else m.group()
def dedup(L,maxR=None):
    r=set()
    for i in L:
        if not i in r: yield i
        r.add(i)
        if len(r)==maxR: return
def next_buses():
    r=" and ".join(
        dedup((
            re.sub(
                "^[0-9]+:[0-9][0-9]",_untracked,
                re.sub(
                    ".* DUE","due",
                    t.replace("min", "minute")))
            for t in re.findall(
                    '(?<=<div class="single-visit__arrival-time__cell">)[^<]*(?=</div>)',
                    requests.get("https://www.traveline.info/stops/"+busStopCode)
                    .content.decode('utf-8'))
            if not "Cancelled" in t), 2))
    return r if r else "No forthcoming departures"

def lambda_handler(event, context):
    if event['request']['type'] not in ['AMAZON.StopIntent','AMAZON.CancelIntent']:
        return {'version': '1.0','response':{'outputSpeech': {
            'type':'PlainText','text':next_buses(),
            'shouldEndSession':True}}}

if __name__ == "__main__": print(next_buses())
