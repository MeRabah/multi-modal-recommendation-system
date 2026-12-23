"""Build the two checkpoint presentations and their speaking scripts.

Writes ``checkpoints/checkpoint1_presentation`` and
``checkpoints/checkpoint2_presentation`` (``.pptx`` and ``.pdf``), and one
``_script.md`` per deck. The script of each slide is also in the speaker notes
of the PowerPoint file. Same requirements as ``build_slides.py``::

    03_CODE/.venv/bin/python 07_EXTRA/build_checkpoint_slides.py
"""

from __future__ import annotations

from pathlib import Path

from build_slides import (ARCH, FIG, GREEN, INK, MUTED, SHOTS, image, slide, table, text,
                          write_pdf, write_pptx)

HERE = Path(__file__).resolve().parent
OUT = HERE / "checkpoints"
IMG = OUT / "img"
TEAM = "Rabah Messai, Souhil Cheurfi, Zinedine Sassi"
COURSE = "Project 18, Machine Learning 2026-2027, Prof. A. Moussaoui, Ferhat Abbas University, Sétif 1"


def cover(subtitle: str, notes: str) -> dict:
    """The first slide of a deck."""
    return dict(boxes=[
        text(0.9, 2.0, 11.5, 1.6, ["Multi-modal Recommendation", "with Text and Images"], 44, INK, True),
        text(0.9, 4.0, 11.5, 0.6, subtitle, 22, MUTED),
        text(0.9, 5.5, 11.5, 1.1, [TEAM, COURSE], 18, INK),
    ], notes=notes)


PRODUCTS = [(0, "Calvin Klein ck one Eau de Toilette"), (8, "Baxter of California Daily Protein Shampoo"),
            (202, "La Roche-Posay Anthelios Sunscreen SPF 60"), (115, "Juicy Couture Women's Perfume")]

CHECKPOINT1 = [
    cover("Checkpoint 1: topic, dataset, planned model and task distribution",
          "Hello. This is our presentation for checkpoint 1. We will present the topic, the dataset, "
          "the model we plan to build, and how we share the work."),
    slide("The topic: a new product has no buyers yet",
          table(0.7, 1.7, [2.6, 2.1, 2.1, 2.1, 2.1], [["", "Perfume", "Shampoo", "Cream", "New serum"],
                                                     ["Customer 1", "bought", "", "bought", "?"],
                                                     ["Customer 2", "", "bought", "bought", "?"],
                                                     ["Customer 3", "bought", "bought", "", "?"]],
                0.62, 20, {(r, 4) for r in range(4)}),
          text(0.7, 4.6, 11.9, 2.0, ["Collaborative filtering learns from past purchases only.",
                                     "The last column is empty, so the new product is never recommended. This is the cold-start problem."], 22),
          notes="Most recommender systems learn from past purchases. This is called collaborative filtering. In this small "
                "example, nobody has bought the new serum yet. Its column is empty, so the system has nothing to learn "
                "from, and it never recommends it. This is the cold-start problem."),
    slide("Our idea: look at the product itself",
          table(0.7, 1.8, [3.0, 3.0, 3.0, 2.9], [["Text", "Picture", "Purchases", "Recommendations"],
                                                 ["Title, brand and description", "The product photo",
                                                  "What customers bought before", "For known and new products"]],
                0.8, 19, {(0, 3), (1, 3)}),
          text(0.7, 4.0, 11.9, 2.4, ["Our question: do text and pictures help to recommend products that nobody has bought yet?",
                                     "A new product already has a page with a description and a picture on its first day."], 22),
          notes="But a new product is not completely unknown. On its first day, it already has a page with a title, a "
                "description and a picture. Our idea is to use this content together with past purchases. Our question "
                "is simple: do text and pictures help to recommend products that nobody has bought yet?"),
    slide("What the project asks for",
          table(0.7, 1.7, [4.4, 7.5], [["Required task", "What we plan"],
                                      ["Text and image vectors", "Sentence-transformers (MiniLM) for text, CLIP for pictures"],
                                      ["Fusion with a collaborative signal", "A two-tower model with a multi-modal product tower"],
                                      ["Global and cold-start metrics", "Recall@K and nDCG@K, for all, known and new products"],
                                      ["Ablation", "Text only, image only, text + image, text + image + purchases"]], 0.7, 19),
          notes="The project brief has four required tasks. First, turn text and pictures into vectors. Second, combine "
                "them with a collaborative signal. Third, measure the results for all products and for new products "
                "separately. Fourth, run an ablation, where we remove one source at a time to see what each one brings."),
    slide("The dataset: Amazon Review Data 2018",
          table(0.7, 1.7, [3.6, 8.3], [["Question", "Answer"],
                                      ["Categories we compared", "Industrial and Scientific, Luxury Beauty, Musical Instruments"],
                                      ["Our choice", "Luxury Beauty: it fits the size limit and has the most usable rows"],
                                      ["What it contains", "Reviews with user, product, rating and date; title, brand, description, picture"],
                                      ["After cleaning", "18,559 reviews, 1,833 users, 838 products"],
                                      ["Sparsity", "98.8 % of the user-product matrix is empty"]], 0.7, 18),
          notes="For the data, we use the Amazon reviews of 2018. We compared three categories and chose Luxury Beauty, "
                "because it fits the size limit and has the most usable rows. After cleaning, we have about eighteen "
                "thousand five hundred reviews, from 1,833 users, on 838 products. Almost 99 percent of the matrix is empty."),
    slide("Real products from the dataset",
          *[image(IMG / f"product_{i}.jpg", 0.7 + k * 3.05, 1.7, 2.75, 3.4) for k, (i, _) in enumerate(PRODUCTS)],
          *[text(0.7 + k * 3.05, 5.3, 2.75, 1.0, t, 16, INK, True) for k, (_, t) in enumerate(PRODUCTS)],
          text(0.7, 6.4, 11.9, 0.6, "Each product has a picture, a title and a description.", 19, MUTED),
          notes="Here are four real products from the dataset. Each one has a picture, a title and a description. "
                "For a new product, this is all the model can know."),
    slide("Cleaning the data",
          table(0.7, 1.7, [6.4, 5.5], [["Step", "Why"],
                                      ["Keep products with both a text and a picture", "The model needs both"],
                                      ["Keep one review per user and product", "A repeated review is not a second purchase"],
                                      ["Remove products whose picture is an advertising banner", "The picture says nothing about the product"],
                                      ["5-core filter: at least 5 reviews per user and product", "Very rare users and products are too noisy"],
                                      ["Number users and products, download the pictures", "Ready for training"]], 0.7, 18),
          text(0.7, 6.2, 11.9, 0.6, "The scripts are in 03_CODE/src/data, so anyone can repeat these steps.", 18, MUTED),
          notes="We clean the data in five steps. We keep products that have both a text and a picture. We keep one review "
                "per user and product. We remove products whose picture is only an advertising banner. Then we apply a "
                "5-core filter, so every user and every product has at least five reviews. Finally, we number everything "
                "and download the pictures. The scripts are in the repository, so anyone can repeat them."),
    slide("What the data looks like",
          image(FIG / "dataset.png", 0.6, 1.5, 12.1, 4.3),
          text(0.7, 6.0, 11.9, 1.0, "We train on the past and test on the most recent 10 %, because a random split would leak the future.", 20),
          notes="On the left, we see that a few products get many reviews, and most products get few. On the right, we see "
                "the split. We train on the past, and we test on the most recent ten percent. A random split would let the "
                "model see the future."),
    slide("Baselines: what our model has to beat",
          table(0.7, 1.7, [2.8, 6.8, 2.3], [["Baseline", "Idea", "New products?"],
                                           ["Popularity", "Recommend the best-sellers to everyone", "No"],
                                           ["Item-kNN", "Products bought by the same customers are similar", "No"],
                                           ["BPR-MF", "One vector per user and per product, learned from purchases", "No"],
                                           ["Text or image kNN", "Products that read or look like past purchases", "Yes"]],
                0.75, 19, {(4, 2)}),
          notes="Our model has to beat simple baselines. Popularity recommends the best-sellers. Item-kNN uses products "
                "bought by the same customers. BPR-MF learns one vector for each user and each product. These three use "
                "purchases only, so they cannot reach new products. The last baseline compares text or pictures directly."),
    slide("The planned model: two towers",
          image(ARCH / "model.png", 0.6, 1.5, 12.1, 4.3),
          text(0.7, 5.95, 11.9, 1.2, ["One tower reads the product, the other reads the customer; the score is their dot product.",
                                      "ID dropout: in training we sometimes hide the product ID, so the model learns to rely on text and picture."], 19),
          notes="Our main model has two towers. The first tower reads the product: its description, its picture and its "
                "title. A learned gate gives a weight to each source. The second tower reads the customer, from the "
                "products they bought before. The score is the dot product of the two vectors. We also plan to use ID "
                "dropout. During training, we sometimes hide the product ID. The model must then rely on the text and the "
                "picture, exactly as it will for a new product."),
    slide("How we will measure success",
          text(0.7, 1.7, 11.9, 5.0, ["Rank all products for each test customer and look at the top 10 and top 20.",
                                     "Recall@K: how many of the later purchases are in the list.",
                                     "nDCG@K: the same, but a good product near the top counts more.",
                                     "Three results each time: all products, known products, new products.",
                                     "All settings are chosen on validation data, never on test data."], 23),
          notes="To measure success, we rank all products for each customer, and we look at the first ten and the first "
                "twenty. Recall counts how many later purchases we found. nDCG also rewards a good position in the list. "
                "We always report all products, known products and new products."),
    slide("Who does what",
          table(0.7, 1.7, [7.0, 4.9], [["Part of the work", "Planned lead"],
                                      ["Data and features: cleaning, time split, text and image vectors", "Souhil Cheurfi, helped by Zinedine Sassi"],
                                      ["Models: baselines", "Souhil Cheurfi and Rabah Messai"],
                                      ["Models: two-tower model", "Rabah Messai"],
                                      ["Evaluation, demo and report", "Zinedine Sassi and Rabah Messai"]], 0.75, 19),
          notes="The work has three parts: the data and features, the models, and the evaluation with the demo and the "
                "report. The table shows the planned leads."),
    slide("Next steps and risks",
          table(0.7, 1.7, [2.9, 3.2, 2.9, 2.9], [["1. Data", "2. Checkpoint 2, 22 December", "3. Final work", "4. Upload, 5 January"],
                                                ["Clean data, time split, text and image vectors", "One baseline and the first advanced model running",
                                                 "Ablation, demo, report and slides", "Complete package"]], 1.0, 17, {(0, 3)}),
          text(0.7, 4.1, 11.9, 2.8, ["Small dataset: the model may overfit, so we use several random seeds.",
                                     "Weak pictures: some are only boxes, so the gate can lower their weight.",
                                     "5-core filter: new products will get reviews later, so scores can be optimistic."], 21),
          notes="The next step is checkpoint 2, with a working baseline and a first advanced model. After that come the "
                "ablation, the demo and the report. We also know the risks: the dataset is small, some pictures say "
                "little, and the 5-core filter can make the results look better. Thank you for listening."),
]

CHECKPOINT2 = [
    cover("Checkpoint 2: one baseline and one advanced model, both working",
          "Hello. This is our presentation for checkpoint 2. We show one baseline and one advanced model, both working."),
    slide("New products get most of the future purchases",
          text(0.7, 1.9, 4.6, 1.5, "56 %", 88, GREEN, True),
          text(0.7, 3.6, 4.6, 1.5, "of test purchases are for products that had no review when the models were trained", 20, MUTED),
          text(6.1, 1.9, 6.5, 4.6, ["Collaborative filtering learns from past buyers.",
                                    "A new product has none, so it is never recommended."], 23),
          notes="Collaborative filtering cannot recommend a product that nobody has bought yet. In our test period, these "
                "new products get 56 percent of the purchases."),
    slide("The data: Amazon Luxury Beauty, split by date",
          image(FIG / "dataset.png", 0.6, 1.6, 12.1, 4.3),
          text(0.7, 6.1, 11.9, 0.9, "18,559 reviews, 1,833 users, 838 products. Train on the past, test on the most recent 10 %.", 20),
          notes="We use Amazon Luxury Beauty, with about eighteen thousand five hundred reviews. We train on the past, and "
                "test on the most recent ten percent."),
    slide("The two-tower model, then BPR-MF re-ranking",
          image(ARCH / "model.png", 0.6, 1.5, 12.1, 4.4),
          text(0.7, 6.05, 11.9, 1.0, ["Gated fusion: a softmax gives one weight per source; the product vector is the weighted sum.",
                                      "Re-ranking: BPR-MF re-orders the known products only; new products keep their place."], 19),
          notes="Our two-tower model reads the description, the picture and the title. In the code, a softmax gives one "
                "weight to each source, and the product vector is the weighted sum. Then BPR-MF re-orders the known "
                "products only. Known products swap places, and new products keep their position."),
    slide("The code and the tests",
          image(ARCH / "pipeline.png", 0.6, 1.5, 7.8, 5.4),
          text(8.7, 1.8, 4.0, 5.0, ["03_CODE: source code, notebooks and tests, with the required folders.",
                                    "The Git history keeps every commit with its author.",
                                    "26 automated tests check the data split, the metrics and the models. All of them pass.",
                                    "Command: python -m pytest -q"], 19),
          notes="Here is the repository, with the required folders, the source code and the tests. The Git history keeps "
                "every commit with its author. We have 26 automated tests. They check the data split, the metrics and the "
                "models, and they all pass. If there is time, run them live with python -m pytest -q."),
    slide("Baseline and advanced model, same test",
          table(0.7, 1.7, [5.2, 2.2, 2.2, 2.3], [["Test, seed 0, Recall@20", "All", "Known", "New"],
                                                 ["Baseline: BPR-MF", "0.082", "0.191", "0.000"],
                                                 ["Advanced: two-tower + BPR re-ranking", "0.110", "0.166", "0.068"]],
                0.75, 21, {(2, 1), (2, 3)}),
          text(0.7, 4.3, 11.9, 2.6, ["python -m src.evaluation.evaluate --model bpr --stage test --seed 0",
                                     "python -m src.evaluation.evaluate --model two_tower_bpr --stage test --seed 0",
                                     "Mean of three seeds for the advanced model: 0.108. The advanced model trains in about 15 seconds."], 18, MUTED),
          notes="Now the baseline. BPR-MF is trained and tested. Recall at 20 is 0.082 overall. On new products, called "
                "cold in the code, it is exactly zero. Then the multi-modal model, on the same data and with the same test. "
                "This run gives 0.110 overall, and the model now finds new products. This is one random seed. The mean of "
                "three seeds is 0.108."),
    slide("Demo: one known customer",
          image(SHOTS / "demo_known_user.png", 0.5, 1.4, 7.4, 5.8),
          text(8.4, 1.8, 4.3, 5.0, ["Top: what the customer bought before October 2017.",
                                    "Left: BPR-MF. Right: our model. Green frame: a product bought later.",
                                    "Our model finds two of the four later purchases, both new. BPR-MF finds none.",
                                    "The demo uses the simpler content-only version of the model."], 19),
          notes="This is our web demo. It runs on this computer. At the top is what one customer bought before October 2017. "
                "To be clear, the demo uses a simpler version of our model, with content only and no ID embeddings. On the "
                "left is BPR-MF, and on the right is our model. A green frame is a product the customer really bought later. "
                "Our model finds two of the four later purchases, and both are new products. BPR-MF finds none. The coloured "
                "line shows how much each source counts. We chose this customer because the difference is easy to see. For "
                "most customers, neither list of ten contains a later purchase. We can open any of the 732 test customers."),
    slide("Demo: a new visitor and similar products",
          image(SHOTS / "demo_new_visitor.png", 0.5, 1.5, 6.0, 4.6),
          image(SHOTS / "demo_similar_products.png", 6.8, 1.5, 6.0, 4.6),
          text(0.7, 6.3, 11.9, 0.8, "No account and no history: the recommendations come only from the text and pictures of the chosen products.", 18),
          notes="A new visitor has no account and no history. They search, and pick a few products they like, here two "
                "shampoos. The recommendations come only from the text and the pictures of these products. We can also "
                "search for similar products. For a perfume, the model finds other perfumes, mostly from the same brand."),
    slide("Results: mean of three seeds",
          image(FIG / "results.png", 0.5, 1.5, 7.6, 5.5),
          text(8.4, 1.8, 4.3, 5.0, ["Chosen on validation: 0.108, against 0.082 for BPR-MF.",
                                    "Purchase-only models stay at 0 on new products.",
                                    "The simpler demo version reaches 0.131, but we built it after seeing test results, so this gain must be confirmed."], 19),
          notes="These are the results, as the mean of three seeds. The model we chose on validation goes from 0.082 to "
                "0.108. Methods that use only purchases stay at zero on new products. The simpler version from the demo "
                "reaches 0.131. But we built it after seeing test results, so this gain must still be confirmed."),
    slide("Text and pictures complete each other",
          image(FIG / "modalities.png", 0.5, 1.6, 7.6, 4.9),
          text(8.4, 1.8, 4.3, 5.0, ["On new products: text 0.064, pictures 0.054, both together 0.086."], 21),
          notes="Text and pictures complete each other. On new products, text alone gives 0.064, pictures alone 0.054, and "
                "both together 0.086."),
    slide("Limits and next steps",
          text(0.7, 1.7, 11.9, 5.0, ["The result depends on the date of the split.",
                                     "When product variants are merged, BPR-MF wins on validation: 0.345 against 0.330.",
                                     "Next: confirm the simpler model on other categories and other dates."], 23),
          notes="There are limits. The result depends on the date of the split. When we merge product variants, BPR-MF wins "
                "on validation, with 0.345 against 0.330. The next step is to confirm the simpler model on other categories "
                "and other dates. Thank you for listening."),
]


def write_script(path: Path, title: str, slides: list) -> None:
    """Write the speaking script: one section per slide."""
    lines = [f"# {title}: speaking script", "", f"{len(slides)} slides, about 4 minutes. The same text is in the speaker notes.", ""]
    for n, s in enumerate(slides, 1):
        head = " ".join(s["boxes"][0]["paras"]) if n > 1 else "Title"
        lines += [f"## Slide {n}: {head}", "", s["notes"], ""]
    path.write_text("\n".join(lines))


if __name__ == "__main__":
    for name, title, slides in (("checkpoint1", "Checkpoint 1", CHECKPOINT1), ("checkpoint2", "Checkpoint 2", CHECKPOINT2)):
        write_pptx(OUT / f"{name}_presentation.pptx", slides, f"{title}: Multi-modal Recommendation with Text and Images")
        write_pdf(OUT / f"{name}_presentation.pdf", slides)
        write_script(OUT / f"{name}_script.md", title, slides)
        print(name, len(slides), "slides")
