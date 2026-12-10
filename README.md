# Deploy ADK agents to Agent Runtime
 
Step-by-step instructions. Lab link: https://www.skills.google/focuses/167203
 
Each step has commands to copy into Cloud Shell, **✅ what you should see**, and **🛑 what to do if it fails**. Wait at each **🙋 Checkpoint** before moving on.
 
---
 
## ⚠️ Read this first
 
1. **Use the lab's own account only.** Open the console in an **incognito window** and sign in with the username and password from the lab panel.
2. **Use the lab's copy buttons for blocks that contain your project ID.** In this guide those blocks read your project ID automatically, but the lab's copy button works too.
3. **Deploying takes about 10 minutes.** Don't close Cloud Shell while it runs. You can keep reading the lab while you wait.
4. **"Check my progress" lags.** If it isn't green, wait 30 to 60 seconds and click again.
 
---
 
## Task 0. Start the lab and open the console
 
**0.1** Open the lab: https://www.skills.google/focuses/167203 and click **Start Lab**.
 
**0.2** Right-click **Open Google Cloud console** and choose **Open link in incognito window**.
 
**0.3** Sign in with the **Username** and **Password** from the lab panel. If you see *Choose an account*, click **Use another account**.
 
**0.4** Click through: accept the terms, skip recovery options and 2-step verification, and don't start a free trial.
 
✅ **What you should see:** the Google Cloud console, with a project ID that starts with `qwiklabs-gcp-` at the top.
 
🙋 **Checkpoint:** everyone is in the console with the lab account.
 
---
 
## Task 1. Install ADK and set up your environment
 
### 1.1 Open the Cloud Shell Editor
 
1. Click **Activate Cloud Shell** (`>_`, top right) and click **Continue**. If asked, click **Authorize**.
2. In the Cloud Shell panel, click **Open in new window**.
3. Click **Open Editor** (pencil icon).
4. Click the **Explorer** icon on the left, then **Open Folder**, then **OK** (your home folder).
5. Close any tutorial or Gemini panels on the right.
 
✅ **What you should see:** a code editor on top and a terminal at the bottom. Use this window for the rest of the lab.
 
### 1.2 Download the lab code
 
Paste into the **terminal**:
 
```bash
cd ~
export PROJECT_ID=$(gcloud config get-value project)
gcloud storage cp -r gs://${PROJECT_ID}-bucket/adk_to_agent_engine .
ls adk_to_agent_engine
```
 
✅ **What you should see:** a list that includes `transcript_summarization_agent`, `requirements.txt`, `query_agent_engine.py` and `agent_engine_utils.py`.
 
🛑 **If it fails:** `BucketNotFound` means the project ID is wrong. Run `gcloud config get-value project` and check it matches the lab panel.
 
### 1.3 Install ADK
 
```bash
cd ~
export PATH=$PATH:"/home/${USER}/.local/bin"
python3 -m pip install -r adk_to_agent_engine/requirements.txt
adk --version
```
 
✅ **What you should see:** the install finishes, then `adk --version` prints a version number.
 
🛑 **If it fails:** `adk: command not found` means the PATH line didn't run. Run the `export PATH=...` line again, then `adk --version`.
 
### 1.4 Create the `.env` file
 
This file tells the agent which project, region and model to use.
 
👉 **Use the lab's copy button for this block.** It fills in your project ID **and the correct model name** for you. It looks like this:
 
```bash
cd ~/adk_to_agent_engine
cat << EOF > .env
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=<your project ID>
GOOGLE_CLOUD_LOCATION=us-central1
MODEL=<model name from the lab>
EOF
```
 
Then copy it into the agent's folder so the deployed agent can use it:
 
```bash
cd ~/adk_to_agent_engine
cp .env transcript_summarization_agent/.env
cat transcript_summarization_agent/.env
```
 
✅ **What you should see:** four lines with your real project ID and a model name. **No** `<...>` placeholders.
 
💡 Files that start with a dot are hidden in the editor. To see them, use **View → Toggle Hidden Files**.
 
🙋 **Checkpoint:** everyone sees their `.env` printed with real values.
 
---
 
## Task 2. Deploy the agent to Agent Runtime
 
### 2.1 Look at the agent
 
In the editor, open `adk_to_agent_engine/transcript_summarization_agent/agent.py`.
It's a simple agent that **summarizes customer-service transcripts**.
 
### 2.2 Add a `requirements.txt` for the agent
 
Agent Runtime needs to know which packages to install.
 
1. In the editor, **right-click** the `transcript_summarization_agent` folder (click **Allow** if asked).
2. Choose **New File...** and name it `requirements.txt`.
3. Paste this in and save (**Ctrl+S** or **Cmd+S**):
 
```text
google-cloud-aiplatform[agent_engines,adk] == 1.156.0
cloudpickle == 3.1.2
fire==0.7.0
```
 
Or create it from the terminal instead:
 
```bash
cd ~/adk_to_agent_engine
cat << 'EOF' > transcript_summarization_agent/requirements.txt
google-cloud-aiplatform[agent_engines,adk] == 1.156.0
cloudpickle == 3.1.2
fire==0.7.0
EOF
cat transcript_summarization_agent/requirements.txt
```
 
✅ **What you should see:** the three lines above.
 
### 2.3 Deploy
 
```bash
cd ~/adk_to_agent_engine
export PROJECT_ID=$(gcloud config get-value project)
export PATH=$PATH:"/home/${USER}/.local/bin"
adk deploy agent_engine transcript_summarization_agent \
  --display_name "Transcript Summarizer" \
  --region us-central1 \
  --staging_bucket gs://${PROJECT_ID}-bucket
```
 
⏳ This takes **about 10 minutes**. Leave it running.
 
What's happening:
- ADK bundles your agent, its `requirements.txt` and the `.env` file
- the bundle is uploaded to your Cloud Storage bucket
- Agent Runtime builds a container and starts your agent
 
✅ **What you should see:** lines like `Staging all files in...`, `Files and dependencies resolved`, `Deploying...`, and finally a success message with a `reasoningEngines/...` resource name.
 
🛑 **If it fails:**
- `adk: command not found`: run the `export PATH=...` line again
- an error about `requirements.txt`: check the file is **inside** `transcript_summarization_agent`, not next to it
- a permission or quota error: wait 1 minute and run the same `adk deploy` command again
 
🎯 **Check my progress:** *Deploy your agent*
 
🙋 **Checkpoint:** while it deploys, answer the lab's short quiz together.
 
---
 
## Task 3. Give the agent access, then query it
 
### 3.1 Grant the service agent one role
 
Before the deployed agent can call Gemini, its **service agent** needs permission. We give it **only the one role it needs**.
 
1. In the console search bar, type **IAM** and open **IAM**.
2. Tick **Include Google-provided role grants** (top right of the table).
3. Find **AI Platform Reasoning Engine Service Agent**
   (`service-PROJECT_NUMBER@gcp-sa-aiplatform-re.iam.gserviceaccount.com`).
   Tip: use the filter box and type `reasoning`.
4. Click the **pencil** (edit) icon on that row.
5. Click **+ Add another role**.
6. In **Select a role**, type and pick **Agent Platform User**.
7. Click **Save**.
 
✅ **What you should see:** the service agent's row now lists **Agent Platform User**.
 
🛑 **If you can't find it:** make sure **Include Google-provided role grants** is ticked, and that the deploy in Task 2 has finished.
 
### 3.2 Query the deployed agent
 
In the editor, open `adk_to_agent_engine/query_agent_engine.py` and read it. It sends a sample transcript to your deployed agent.
 
Run it (use the lab's copy button if it differs):
 
```bash
cd ~/adk_to_agent_engine/transcript_summarization_agent
python3 query_agent_engine.py
```
 
✅ **What you should see:** a line starting `[remote response]` with a short summary of the transcript, for example about a customer who wants to buy a boat.
 
🛑 **If it fails:**
- `No such file`: run it from `~/adk_to_agent_engine` instead: `cd ~/adk_to_agent_engine && python3 query_agent_engine.py`
- `Permission denied` or `403`: the role in 3.1 isn't saved yet, or hasn't taken effect. Wait 1 to 2 minutes and run it again.
- the agent isn't found: the deploy in Task 2 hasn't finished yet
 
🎯 **Check my progress:** *Query an agent*
 
🙋 **Checkpoint:** everyone has a `[remote response]` summary.
 
---
 
## Task 4. View and delete the agent
 
### 4.1 Explore the dashboard
 
1. In the console search bar, type **Agent Platform**, then go to **Agents → Deployments**.
2. Click **Transcript Summarizer**.
3. Look at the **Evaluation**, **Traces** and **Sessions** tabs.
4. Try the **Playground**: paste a short conversation and ask for a summary.
 
### 4.2 Copy the agent's resource name
 
1. At the top, click **Service Configuration**, then the **Deployment details** tab.
2. Copy the **Resource name**. It looks like:
   `projects/qwiklabs-gcp-.../locations/us-central1/reasoningEngines/1234567890123456789`
 
### 4.3 Delete the agent
 
In the terminal, paste this, then **replace `REPLACE_WITH_AE_ID`** with the resource name you copied:
 
```bash
cd ~/adk_to_agent_engine
python3 agent_engine_utils.py delete REPLACE_WITH_AE_ID
```
 
✅ **What you should see:**
```
Deleting AgentEngine resource: projects/.../reasoningEngines/...
...
AgentEngine resource deleted: projects/.../reasoningEngines/...
```
 
Refresh **Agents → Deployments** in the console. The agent is gone.
 
🛑 **If it fails:** `NotFound` usually means part of the resource name is missing. Copy the **whole** name from Deployment details again.
 
🎯 **Check my progress:** *List and delete agents*
 
🎉 **Done!** All three checks should be green.
 
---
 
## Quick fixes
 
| Problem | Fix |
|---|---|
| `adk: command not found` | `export PATH=$PATH:"/home/${USER}/.local/bin"` |
| `BucketNotFound` when copying the code | Check `gcloud config get-value project` matches the lab panel |
| `.env` still shows `<...>` | Re-create it with the lab's copy button in Task 1 |
| Deploy fails on `requirements.txt` | The file must be inside `transcript_summarization_agent/` |
| Query gives `403` / permission denied | Finish Task 3.1, wait 1 to 2 minutes, run it again |
| Can't find the Reasoning Engine service agent in IAM | Tick **Include Google-provided role grants** |
| Delete gives `NotFound` | Paste the **full** resource name from Deployment details |
| Check my progress isn't green | Wait 30 to 60 seconds and click again |
 
---
 
*If the lab's own instructions change, follow the lab.*
 
