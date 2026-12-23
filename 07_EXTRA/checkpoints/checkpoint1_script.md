# Checkpoint 1: speaking script

13 slides, about 4 minutes. The same text is in the speaker notes.

## Slide 1: Title

Hello. This is our presentation for checkpoint 1. We will present the topic, the dataset, the model we plan to build, and how we share the work.

## Slide 2: The topic: a new product has no buyers yet

Most recommender systems learn from past purchases. This is called collaborative filtering. In this small example, nobody has bought the new serum yet. Its column is empty, so the system has nothing to learn from, and it never recommends it. This is the cold-start problem.

## Slide 3: Our idea: look at the product itself

But a new product is not completely unknown. On its first day, it already has a page with a title, a description and a picture. Our idea is to use this content together with past purchases. Our question is simple: do text and pictures help to recommend products that nobody has bought yet?

## Slide 4: What the project asks for

The project brief has four required tasks. First, turn text and pictures into vectors. Second, combine them with a collaborative signal. Third, measure the results for all products and for new products separately. Fourth, run an ablation, where we remove one source at a time to see what each one brings.

## Slide 5: The dataset: Amazon Review Data 2018

For the data, we use the Amazon reviews of 2018. We compared three categories and chose Luxury Beauty, because it fits the size limit and has the most usable rows. After cleaning, we have about eighteen thousand five hundred reviews, from 1,833 users, on 838 products. Almost 99 percent of the matrix is empty.

## Slide 6: Real products from the dataset

Here are four real products from the dataset. Each one has a picture, a title and a description. For a new product, this is all the model can know.

## Slide 7: Cleaning the data

We clean the data in five steps. We keep products that have both a text and a picture. We keep one review per user and product. We remove products whose picture is only an advertising banner. Then we apply a 5-core filter, so every user and every product has at least five reviews. Finally, we number everything and download the pictures. The scripts are in the repository, so anyone can repeat them.

## Slide 8: What the data looks like

On the left, we see that a few products get many reviews, and most products get few. On the right, we see the split. We train on the past, and we test on the most recent ten percent. A random split would let the model see the future.

## Slide 9: Baselines: what our model has to beat

Our model has to beat simple baselines. Popularity recommends the best-sellers. Item-kNN uses products bought by the same customers. BPR-MF learns one vector for each user and each product. These three use purchases only, so they cannot reach new products. The last baseline compares text or pictures directly.

## Slide 10: The planned model: two towers

Our main model has two towers. The first tower reads the product: its description, its picture and its title. A learned gate gives a weight to each source. The second tower reads the customer, from the products they bought before. The score is the dot product of the two vectors. We also plan to use ID dropout. During training, we sometimes hide the product ID. The model must then rely on the text and the picture, exactly as it will for a new product.

## Slide 11: How we will measure success

To measure success, we rank all products for each customer, and we look at the first ten and the first twenty. Recall counts how many later purchases we found. nDCG also rewards a good position in the list. We always report all products, known products and new products.

## Slide 12: Who does what

The work has three parts: the data and features, the models, and the evaluation with the demo and the report. The table shows the planned leads.

## Slide 13: Next steps and risks

The next step is checkpoint 2, with a working baseline and a first advanced model. After that come the ablation, the demo and the report. We also know the risks: the dataset is small, some pictures say little, and the 5-core filter can make the results look better. Thank you for listening.
