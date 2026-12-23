# Narration of the videos

The times are the start of each part in the narrated video.

## Checkpoint 1: `checkpoint1_video.mp4`

- **0:00** Hello. This is our presentation for checkpoint 1. We will present the topic, the dataset, the model we plan to build, and how we share the work.
- **0:09** Most recommender systems learn from past purchases. This is called collaborative filtering. In this small example, nobody has bought the new serum yet. Its column is empty, so the system has nothing to learn from, and it never recommends it. This is the cold-start problem.
- **0:26** But a new product is not completely unknown. On its first day, it already has a page with a title, a description and a picture. Our idea is to use this content together with past purchases. Our question is simple: do text and pictures help to recommend products that nobody has bought yet?
- **0:44** The project brief has four required tasks. First, turn text and pictures into vectors. Second, combine them with a collaborative signal. Third, measure the results for all products and for new products separately. Fourth, run an ablation, where we remove one source at a time to see what each one brings.
- **1:03** For the data, we use the Amazon reviews of 2018. We compared three categories and chose Luxury Beauty, because it fits the size limit and has the most usable rows. After cleaning, we have about eighteen thousand five hundred reviews, from 1,833 users, on 838 products. Almost 99 percent of the matrix is empty.
- **1:27** Here are four real products from the dataset. Each one has a picture, a title and a description. For a new product, this is all the model can know.
- **1:39** We clean the data in five steps. We keep products that have both a text and a picture. We keep one review per user and product. We remove products whose picture is only an advertising banner. Then we apply a 5-core filter, so every user and every product has at least five reviews. Finally, we number everything and download the pictures.
- **2:00** These are the data scripts. We load the cleaned file, and we find the same numbers again.
- **2:11** On the left, we see that a few products get many reviews, and most products get few. On the right, we see the split. We train on the past, and we test on the most recent ten percent. A random split would let the model see the future.
- **2:26** Our model has to beat simple baselines. Popularity recommends the best-sellers. Item-kNN uses products bought by the same customers. BPR-MF learns one vector for each user and each product. These three use purchases only, so they cannot reach new products. The last baseline compares text or pictures directly.
- **2:46** Our main model has two towers. The first tower reads the product: its description, its picture and its title. A learned gate gives a weight to each source. The second tower reads the customer, from the products they bought before. The score is the dot product of the two vectors.
- **3:03** We also plan to use ID dropout. During training, we sometimes hide the product ID. The model must then rely on the text and the picture, exactly as it will for a new product.
- **3:14** To measure success, we rank all products for each customer, and we look at the first ten and the first twenty. Recall counts how many later purchases we found. nDCG also rewards a good position in the list. We always report all products, known products and new products.
- **3:31** The work has three parts: the data and features, the models, and the evaluation with the demo and the report. The table shows the planned leads.
- **3:43** The next step is checkpoint 2, with a working baseline and a first advanced model. After that come the ablation, the demo and the report. We also know the risks: the dataset is small, some pictures say little, and the 5-core filter can make the results look better. Thank you for listening.

## Checkpoint 2: `demo_video.mp4`

- **0:00** Hello. This is our demonstration for checkpoint 2. We show one baseline and one advanced model, both working.
- **0:07** Collaborative filtering cannot recommend a product that nobody has bought yet. In our test period, these new products get 56 percent of the purchases.
- **0:17** We use Amazon Luxury Beauty, with about eighteen thousand five hundred reviews. We train on the past, and test on the most recent ten percent.
- **0:27** Our two-tower model reads the description, the picture and the title. Then BPR-MF re-orders the known products only.
- **0:36** Here is the repository, with the required folders, the source code and the tests.
- **0:43** The Git history keeps every commit with its author.
- **0:49** This is the fusion. A softmax gives one weight to each source, and the product vector is the weighted sum.
- **0:59** This is the re-ranking. Known products swap places, and new products keep their position.
- **1:07** Now we run the 26 automated tests, live. They check the data split, the metrics and the models.
- **1:21** Now the baseline. BPR-MF is trained and tested live.
- **1:31** Recall at 20 is 0.082 overall. On new products, called cold here, it is exactly zero.
- **1:39** Now the multi-modal model, on the same data and with the same test. It also trains live, which takes about fifteen seconds.
- **1:59** This run gives 0.110 overall, and the model now finds new products. This is one random seed. The mean of three seeds is 0.108.
- **2:11** This is our web demo. It runs on this computer. At the top is what one customer bought before October 2017.
- **2:19** To be clear, the demo uses a simpler version of our model, with content only and no ID embeddings. We come back to it in the results.
- **2:30** On the left is BPR-MF, and on the right is our model. A green frame is a product the customer really bought later.
- **2:38** Our model finds two of the four later purchases, and both are new products. BPR-MF finds none.
- **2:45** The coloured line shows how much each source counts: the description, the picture and the title.
- **2:52** We chose this customer because the difference is easy to see. For most customers, neither list of ten contains a later purchase.
- **3:04** We can open any of the 732 test customers.
- **3:14** A new visitor has no account and no history. They search, and pick a few products they like. Here, two shampoos.
- **3:27** The recommendations come only from the text and the pictures of these products.
- **3:36** We can also search for similar products. For this perfume, the model finds other perfumes, mostly from the same brand.
- **3:49** These are the results, as the mean of three seeds. The model we chose on validation goes from 0.082 to 0.108. Methods that use only purchases stay at zero on new products.
- **4:02** The simpler version from the demo reaches 0.131. But we built it after seeing test results, so this gain must still be confirmed.
- **4:12** Text and pictures complete each other. On new products, text alone gives 0.064, pictures alone 0.054, and both together 0.086.
- **4:24** There are limits. The result depends on the date of the split. When we merge product variants, BPR-MF wins on validation, with 0.345 against 0.330.
- **4:37** The next step is to confirm the simpler model on other categories and other dates. Thank you for listening.
