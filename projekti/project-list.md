# Project tracking list

Topic: 
Member 1 (B1): 
Member 2 (B2): 

## K0 · The data are ready

Date: 

- [ ] The source, version and licence of the dataset are written down.
  - Proof (link, version, download date): 
- [ ] The data load, or the request has been sent and a trial dataset agreed.
  - Proof (running code, or the request confirmation): 
- [ ] Three examples are displayed with their reference.
  - Proof (images with the reference overlaid): 
- [ ] You know who made the reference, and how.
  - Proof (one or two sentences): 
- [ ] You know how well the readers agree, or you have written down that it is unknown.
  - Proof (a number from a paper or from your data, or a note): 
- [ ] The data are de-identified, and nothing that could identify a patient goes to the agent.
  - Proof (a check of headers, file names and text in the image; terms of external services and the dataset licence): 
- [ ] You know the pixel unit, the pixel spacing and what identifies the independent unit.
  - Proof (a record, or a note that there is no ID): 

## K1 · Split and baseline

Date: 

- [ ] The split is made by independent unit and saved as a list of IDs.
  - Proof (a list file in the repository): 
- [ ] Training, validation and test share no IDs. (In topic 06 this applies to the main evaluation; the deliberate control is marked separately.)
  - Proof (the output of the check in code): 
- [ ] The class or target distribution is shown for all three sets.
  - Proof (a table with the number of units and images): 
- [ ] The main metric and its rules are written before testing: unit of computation, empty masks, matching, range.
  - Proof (a few sentences in the repository): 
- [ ] One metric has been computed by hand and agrees with the code.
  - Proof (the calculation on paper and the code output): 
- [ ] The baseline works, and you know how long processing takes.
  - Proof (validation result, time per image): 
- [ ] You have defined what a "large error" is in your topic.
  - Proof (one sentence with a number): 
- [ ] It is confirmed who leads B1 and who leads B2.
  - Proof (names): 

## K2 · Main model

Date: 

- [ ] Normalisation was learned on training, and all choices were made on validation.
  - Proof (the place in the code): 
- [ ] The main validation result is reported with n and the worst case.
  - Proof (the number, n and an image of the worst case): 
- [ ] The log contains the first three checks.
  - Proof (the log): 
- [ ] A triage signal has been chosen that exists at deployment, without the reference.
  - Proof (the signal name and the reasoning): 
- [ ] At least one check of the model's behaviour is planned, with a control.
  - Proof (what is changed, what the control is): 
- [ ] The plan for B1 and B2 is written.
  - Proof (question, comparison and metric for each block): 

## K3 · Development is finished

Date: 

- [ ] All thresholds were chosen on validation and no longer change.
  - Proof (the list of thresholds): 
- [ ] All comparisons and subgroups are written down in advance.
  - Proof (the list): 
- [ ] The confidence-interval code works on validation: it resamples independent units and is paired for comparisons.
  - Proof (the interval on validation): 
- [ ] The check of the model's behaviour with a control is done.
  - Proof (the result with and without the control): 
- [ ] The code and weights are saved, and the project runs from its instructions.
  - Proof (the other member ran it from scratch): 
- [ ] There are draft slides.
  - Proof (up to 10 slides): 

## Final test and submission

Date: 

- [ ] The test was run in one round, for all agreed configurations.
  - Proof (date and code version): 
- [ ] The main result has a 95% interval, n and the unit. With fewer than five independent acquisitions, individual results are shown.
  - Proof (one complete sentence): 
- [ ] Triage is reported with numerator and denominator.
  - Proof (large errors caught and unnecessary alerts): 
- [ ] Comparisons devised after the test are marked as exploratory.
  - Proof (a label next to the result): 
- [ ] The log has at least five checks, three of them at high-risk points.
  - Proof (the log, 2–3 pages): 
- [ ] The result is set against reader agreement, if known.
  - Proof (one sentence): 
- [ ] It is also stated what the result does not prove: the model's intended use and the level of evidence.
  - Proof (the slide on the limits of the conclusion): 
