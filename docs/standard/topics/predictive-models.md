# Predictive models

This page is usually enough. Open a rule only if its "open it if" applies.

| Rule | Open it if… |
|---|---|
| **[CB-029](../rules/CB-029.md)** First, which decision it improves and which figure should move; then, whether a model is needed. | someone proposes training a model |
| **[CB-030](../rules/CB-030.md)** Always compare against the simplest option: the most frequent value, a rule or what is done today. | you are going to choose a model or say that it is good |
| **[CB-031](../rules/CB-031.md)** Remove duplicates and split the data before calculating anything. Train on the past and evaluate on what came later. | you are going to prepare or split data, or the result looks too good |
| **[CB-032](../rules/CB-032.md)** Choose the measure by which error costs more. Never only the percentage of correct predictions. | the cases are rare, or you are going to set the decision threshold |
| **[CB-033](../rules/CB-033.md)** Look at the result by group too, with the number of cases. | the model affects people, or the average looks good |
| **[CB-034](../rules/CB-034.md)** For each run, save code, data, parameters, seed and result, including the bad runs. | you are going to try variants or repeat a run |
| **[CB-035](../rules/CB-035.md)** The model is delivered with its card: what it is for, what it is not for, which data it used and who is responsible. | someone else is going to use the model |
| **[CB-036](../rules/CB-036.md)** Monitor the incoming data, the predictions and how often they are right, with a limit that alerts and someone who decides. | the model is already in use, or about to be |
