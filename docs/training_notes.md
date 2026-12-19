# Training notes: what failed and why

The final recipe is in the README. This page is the part that cost time.

## Version 1 (free Colab T4)
485 training and 52 validation reviews, a 452-token prompt, two epochs. Primary topic reached 73% on the sealed test set, up from 44% for the same model with worked examples in the prompt. Error analysis showed two patterns: thin topics (a handful of training examples each) and reviews with several complaints, where the model always picked the first one named. That led to the "actionable first" rules and to relabelling the whole pool under them.

## Version 2 (free Kaggle T4)
986 reviews, 1,536-token length limit, a prompt of about 950 tokens. Four things went wrong before the first good step:

1. **Out of memory in the loss.** At about 1,400 tokens per example, the table of scores over the 128,000-word vocabulary (one row per word position, in float32, copied several times) was the memory peak, not the model. Fix: ask the model for scores only at the answer positions (`logits_to_keep`) and compute the loss on those. I checked on a tiny model on CPU that the value equals the standard loss.
2. **The batch size was not what I set.** With two GPUs visible, the Trainer silently doubled the batch to 2, so the same error repeated and my answer-only loss, which assumes one review at a time, would have read the wrong positions. The giveaway was the progress bar: 56 steps instead of the expected 112. Fix: make only one GPU visible, and assert the real batch size before training.
3. **bf16 on a T4.** A T4 has no real bf16, so PyTorch emulates it. The first run took about 28 seconds per review; with fp16 it took about 9 (the first run also had the doubled batch, so the comparison is rough). Fix: pick fp16 below compute capability 8.
4. **A conversion run in isolated mode** failed because the converter imports its own helper package. A plain run fixed it.

After the fixes: 2.5 minutes per optimizer step of 16 reviews, 112 steps, about 5 hours.

## Lessons
- Read the real batch size and step count, not the settings.
- Check the first step's speed against a time budget before leaving a long run.
- Measure the weak spot (thin topics, multi-problem reviews) and change the data and the rules before changing the model.
- Keep the test set sealed and untouched, and score every version on the same reviews.
