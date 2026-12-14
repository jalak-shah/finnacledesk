# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: So the message is sent to the server by the chat page. Server sends it to handle() function, and handle() function calls call_gemini() function that queries Gemini. In the end only one file talks with Gemini

Module 3a: We added a MCP program in this module that basically offers the ai 2 tools, searching the handbook and a tool that reads the expense claims csv, the ai interacts with these tools through MCP

Module 3b: In this step we added 2 steps before the tools, a function in guard file checks the message, if it passes the agent in the agent file runs. The agent decides whether to use a tool or stop (if guard rails are passed)

Module 6: In this module we added automatic checks to the project, everytime I push code to github, it runs all the tests and evals. It uses answers saved on my laptop and does not call gemini, so the checks cost nothing and give the same results every time 

2. Module 2: Gemini answers from the rules it finds in the handbook only and it always sites the rule, it does not make up rules if there is any rule mentioned that is not there in the handbook it will simply say not found 

Module 6: The AI is not called in this module as the evals check whether the project gives the expected answers from the answers stored on my laptop and a .yaml file that stores the 14 test cases. If any test fails, then the github push also fails 

3. Module 3a: The AI is not allowed to look at another employee's claims, the tool takes no input at all and it passes the employee's details (the one who's asking) as a hidden field in metadata that the model never sees

Module 3b: The guard checks if the message has any employee ID, if it finds someone else's ID it refuses with a message. This happens before any AI call is made. The agent also has a limit of 4 AI calls so it does not loop endlessly 

Module 4: AI does not decide whether a claim is approved or rejected, a function in the claim rules file checks 3 rules, the meal limit, the claim must be within 30 days and must not be a duplicate. Claim is approved only if it passes all 3 checks.

Module 5: Only the manager can approve or reject a claim using the link that they get, the link has a secure token which is created using secret key, that cannot be changed. If someone changes the link or it gets expired, it will not work 

4. Module 1: Three tries are made, with increasing gap between each attempt. If all three attempts fail, then it displays a polite message to "try again" without the system crashing

5. Module 1: The only information sent to Gemini is the message and instructions. Nothing else is sent, names, IDs or previous history is all made up so its all safe

Module 3a: The model only sees the claim of the person who is asking and not anyone else's, the employee details of the person asking is sent in a hidden field in the metadata 

6. Module 2: Each rule is converted into a vector and the search finds the five rules that are most similar to the question and those ids are stored in a set for the code to check 

Module 3b: The agent works in steps, it first checks the message and then decides whether to use a tool or to stop, it can make maximum of 4 AI calls. The guard uses a pattern to find the employee IDs and runs before the AI call is made

Module 4: The limits are stored in a csv, which means we can change any limit without changing the code, for checking duplicates we create a set of previous vendor and dates and check there

Module 5: So a claim first waits for the manager and then moves to approved or rejected, this chain of steps cannot be altered and the system updates the database only if the claim is still waiting so if the manager clicks more than once only the first click is accepted 

7. Module 1: When I asked the chatbot "What is finnacleDesk?" the stats showed that it took 1 AI call to Gemini, consumed 82 tokens and required 1.6s, if gemini fails then the retry takes 3s longer 

Module 2: Module 2 uses more tokens than module 1 because the handbook rules are also sent

Module 3a: The claim tool does not cost anything as it just reads a csv file and does not call gemeni so it uses no tokens, the moduke 1 and 2 cost still remains 

Module 3b: A question about claims takes 2 AI calls instead of 1, the first call decides which tool to use and the next call prepares the answer. The tokens from both these AI calls are added so it costs more than the earlier modules 

Module 4: Deciding a claim does not cost anything because that function does not call gemini or use any AI tokens 

Module 6: Running evals cost nothing as it uses the answers saved on my laptop and does not call gemini, the eval report shows input and output tokens and performance time, also the hallucination rate 

8. Module 1: I built only call_gemini(), everything else was given. I gave Kiro commands at each step and approved whatever files it had to change and answered whatever questions it had. All steps are recorded in audit.md

Module 2: I built the code that turns the handbook into rules and then searches for the 5 closest rules and puts them in a set

Module 3a: I built the tool that reads the expense claim csv and checks who is asking from metadata and shows only their expense claim and returns an error if the employee's ID is missing in the database 

Module 3b: I built the guard file that stops messages that have other employee's ID to be processed and the agent file that contains the lang graph agent 

Module 4: I built a decide claim function in the claim rules python file, it checks 3 rules and decides whether a claim is accepted, rejected or sent to the manager 

Module 5: I built 4 functions in the links file, the sign and token function creates secure links, the check function checks whether a link is valid or if its expired and the record function makes sure only the first click is saved 

Module 6: I only changed the .yaml file and added two receipt test cases, the eval runner and github actions workflow was already provided 