# Checkpoint 2: speaking script

11 slides, about 4 minutes. The same text is in the speaker notes.

## Slide 1: Title

Hello. This is our presentation for checkpoint 2. We show one baseline and one advanced model, both working.

## Slide 2: New products get most of the future purchases

Collaborative filtering cannot recommend a product that nobody has bought yet. In our test period, these new products get 56 percent of the purchases.

## Slide 3: The data: Amazon Luxury Beauty, split by date

We use Amazon Luxury Beauty, with about eighteen thousand five hundred reviews. We train on the past, and test on the most recent ten percent.

## Slide 4: The two-tower model, then BPR-MF re-ranking

Our two-tower model reads the description, the picture and the title. In the code, a softmax gives one weight to each source, and the product vector is the weighted sum. Then BPR-MF re-orders the known products only. Known products swap places, and new products keep their position.

## Slide 5: The code and the tests

Here is the repository, with the required folders, the source code and the tests. The Git history keeps every commit with its author. We have 26 automated tests. They check the data split, the metrics and the models, and they all pass. If there is time, run them live with python -m pytest -q.

## Slide 6: Baseline and advanced model, same test

Now the baseline. BPR-MF is trained and tested. Recall at 20 is 0.082 overall. On new products, called cold in the code, it is exactly zero. Then the multi-modal model, on the same data and with the same test. This run gives 0.110 overall, and the model now finds new products. This is one random seed. The mean of three seeds is 0.108.

## Slide 7: Demo: one known customer

This is our web demo. It runs on this computer. At the top is what one customer bought before October 2017. To be clear, the demo uses a simpler version of our model, with content only and no ID embeddings. On the left is BPR-MF, and on the right is our model. A green frame is a product the customer really bought later. Our model finds two of the four later purchases, and both are new products. BPR-MF finds none. The coloured line shows how much each source counts. We chose this customer because the difference is easy to see. For most customers, neither list of ten contains a later purchase. We can open any of the 732 test customers.

## Slide 8: Demo: a new visitor and similar products

A new visitor has no account and no history. They search, and pick a few products they like, here two shampoos. The recommendations come only from the text and the pictures of these products. We can also search for similar products. For a perfume, the model finds other perfumes, mostly from the same brand.

## Slide 9: Results: mean of three seeds

These are the results, as the mean of three seeds. The model we chose on validation goes from 0.082 to 0.108. Methods that use only purchases stay at zero on new products. The simpler version from the demo reaches 0.131. But we built it after seeing test results, so this gain must still be confirmed.

## Slide 10: Text and pictures complete each other

Text and pictures complete each other. On new products, text alone gives 0.064, pictures alone 0.054, and both together 0.086.

## Slide 11: Limits and next steps

There are limits. The result depends on the date of the split. When we merge product variants, BPR-MF wins on validation, with 0.345 against 0.330. The next step is to confirm the simpler model on other categories and other dates. Thank you for listening.
