# Transformer Architecture Notes

Transformers replace recurrent sequence processing with attention mechanisms that can relate tokens across a sequence in parallel. A typical encoder block combines multi-head self-attention, a position-wise feed-forward network, residual connections, and normalization.

## Attention

Scaled dot-product attention compares a query with keys, converts the similarity values into weights, and uses those weights to aggregate values. Multi-head attention runs several learned attention projections in parallel so different heads can model different relationships.

## Position information

Because attention alone does not encode token order, transformer systems inject positional information. Implementations may use fixed positional encodings, learned embeddings, or relative/rotary position mechanisms.

## Practical limitations

Attention over long sequences can become expensive because standard dense attention grows quadratically with sequence length. Retrieval-augmented systems partly address context limits by selecting only relevant external passages before generation, but they introduce retrieval errors of their own.
