# Your first session

We will follow Sam, an invented person who has just finished a master's degree in mechanical engineering and wants to do a PhD in robotics. Do each step at the same time with your own answers.

## 1. Open it

After the installation of the [front page](../README.md#start), the last command prints something like this and opens your browser:

```text
PhD Compass: http://127.0.0.1:5173
Private workspace: C:\...\.phd-compass
Ctrl+C stops the server.
```

The second line is the folder with your data. It is on your computer, and it is empty now.

## 2. Answer the interview

It has four steps. Only three answers are required, the ones marked with an asterisk, and you can come back to change them.

| Question | Sam's answer |
|---|---|
| What research question or direction pulls you in? * | How can robots notice that they are about to fail, and slow down in time? |
| What have you studied or worked on? * | Master's in mechanical engineering. My thesis simulated a robot arm with a weak motor. |
| What could you contribute? | I can build simulators and compare controllers fairly. |
| What do you want to learn during your PhD? * | How to test controllers on a real robot. |

The first answer is the most important one. *Robotics* is a topic, and thousands of professors work on it. *How can robots notice that they are about to fail* is a question, and it already leaves most of them out.

The third step asks for examples: a paper or a project that you liked, or one that you did not, and why. It is optional and it helps a lot. Two people can like the same paper for opposite reasons.

In the second step, be careful with the difference between a preference and a limit. If you write *I would like Europe*, nobody is left out. If you add a country to the excluded list, the program will tell you not to write to anybody there, no matter how good their science is.

At the end you see a summary. Read it, mark the box and press **Save confirmed profile**. If you change your mind in a month, answer again. The old answers are kept, and so is the research that was done with them.

## 3. Add a name

Press **Add a lead**. A lead is a name that caught your attention: a professor, a group or a project. Sam writes:

| Field | Example |
|---|---|
| Name / group | Alex Example |
| Institution hint | Example University |
| Country hint | Exampleland |
| Scientific lead or question | Their group tests robots that keep working with damaged motors. |
| Source pointer | The address of the page where you found them |

Open the new entry and you will see this:

```text
Scientific relevance      unknown / not assessed
Supervision               unknown / not assessed
Contact preparation       unknown / not assessed
Opportunity / funding     unknown / not assessed
Destination               unknown / not assessed
```

This is correct. You have a name and a hunch, and nobody has checked anything yet.

## 4. Ask your agent to investigate

With the [two skills installed](installation.md), Sam writes to the agent:

```text
Use $phd-supervisor-research to investigate Alex Example, from Example University,
for my confirmed profile. Is there a real connection between their recent work and
my question? Stop when you have enough to decide.
```

The agent opens official pages and papers, and saves what it reads. It writes short statements, each with the exact sentence that supports it, and then reviews them one by one. The number of searches has a limit, so it can't go on forever. When it finishes, it can add the result to your list with one command. You will find that command in the entry of each person, under **Agent import command**.

## 5. Read the answer

Each of the five boxes now has its own answer. *Contact preparation* tells you what to do next:

| It says | It means |
|---|---|
| contact ready | There is enough to write a serious message. It does not mean that they will accept you |
| deepen science first | The connection with your question is not clear yet |
| verify supervision first | We don't know if this person supervises PhD students |
| verify identity first | We could be mixing two people with the same name |
| verify destination first | We don't know where they work now |
| keep on radar | This is a group or a project. Choose a person first |
| do not contact | Their work is not close to yours, they don't supervise PhDs, or you excluded that country |

Below you can open every statement and read the sentence that supports it, with a link to its source. Read at least one of their papers yourself. An agent can misunderstand a text, and the person who receives your message will notice.

## 6. Keep going

Mark your favorites, write notes, and archive the names that you discard. Archiving does not delete anything.

If you want a copy of your profile and your list, press **Export private data**. That file does not include the saved evidence. For a complete copy, copy the whole folder of step 1.

To stop the program, press Ctrl+C in the terminal. To open it again, run the last command of the installation.
