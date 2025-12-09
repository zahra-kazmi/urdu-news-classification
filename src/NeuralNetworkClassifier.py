# %%
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.preprocessing import LabelEncoder
import numpy as np
import pandas as pd
from gensim.models.keyedvectors import KeyedVectors

# Load Data
df1 = pd.read_csv(r'C:\Users\HP\Downloads\Model 1 (3)\Model 1\scraping_with_EDA\scraping.ipynb\cleaned_combined_articles.csv')
texts = df1['cleaned_content']
labels = df1['gold_label']

# Tokenization (splitting the cleaned text)
def preprocess_for_tokenization(var):
    return var.split()

processed_texts = df1['cleaned_content'].apply(preprocess_for_tokenization)

# Load Pre-trained Word Embeddings (FastText for Urdu)
# embedding_model = KeyedVectors.load_word2vec_format('cc.ur.300.vec', binary=False)  # Path to FastText Urdu embeddings
embedding_model = KeyedVectors.load_word2vec_format(r'C:\Users\HP\Downloads\Model 1 (3)\Model 1\scraping_with_EDA\scraping.ipynb\cc.ur.300.vec', binary=False)

# Convert Text to Word Embeddings (average word vectors for each document)
def preprocess_with_embeddings(text, embedding_model):
    tokens = text.split()
    word_vectors = []
    for token in tokens:
        if token in embedding_model:
            word_vectors.append(embedding_model[token])
        else:
            word_vectors.append(np.zeros(embedding_model.vector_size))  # Use zero vector if the word is not in the embedding
    if word_vectors:
        return np.mean(word_vectors, axis=0)  # Averaging the word vectors to get a document-level embedding
    else:
        return np.zeros(embedding_model.vector_size)  # Return zero vector if no valid words

# Apply word embedding conversion to all texts
processed_embeddings = df1['cleaned_content'].apply(lambda x: preprocess_with_embeddings(x, embedding_model))

# Convert the embeddings to a NumPy array for model input
X_embeddings = np.array(processed_embeddings.tolist())

# Encode labels into numerical values
label_encoder = LabelEncoder()
y = label_encoder.fit_transform(labels)

# Convert to PyTorch Tensors
X_tensor = torch.tensor(X_embeddings, dtype=torch.float32)
y_tensor = torch.tensor(y, dtype=torch.long)


# Train-Test Split Function
def train_test_split(X, y, test_size=0.2, random_state=42):
    np.random.seed(random_state)
    indices = np.arange(len(X))
    np.random.shuffle(indices)
    split_i = int(len(X) * (1 - test_size))
    train_indices= indices[:split_i]
    test_indices = indices[split_i:]
    return X[train_indices], X[test_indices], y[train_indices], y[test_indices]

# Split the data
X_train, X_test, y_train, y_test = train_test_split(X_embeddings, y, test_size=0.2)


# Neural Network Architecture
class NN_Classification_Texts(nn.Module):

    def __init__(self, input_size, hidden_size, output_size):
        super(NN_Classification_Texts, self).__init__()
        self.hidden1 = nn.Linear(input_size, hidden_size)  # 1st hidden layer
        self.hidden2 = nn.Linear(hidden_size, hidden_size)  # 2nd hidden layer
        self.output = nn.Linear(hidden_size, output_size)   # output layer

    def forward(self, x):  # forward pass
        x = torch.relu(self.hidden1(x))  # ReLU after 1st hidden layer
        x = torch.relu(self.hidden2(x))  # ReLU after 2nd hidden layer
        x = self.output(x)               # output layer
        return x


# Hyperparameters
input_size = X_train.shape[1]  # feature number (dimension of word embeddings, e.g., 300 for FastText)
hidden_size = 128  
output_size = len(np.unique(y))  # number of unique labels

# Instantiate the model
model = NN_Classification_Texts(input_size, hidden_size, output_size)

# Loss and Optimizer
ce_loss = nn.CrossEntropyLoss()  # For multiclass classification
optimizer = optim.Adam(model.parameters(), lr=0.001)  

# Training Hyperparameters
epochs = 50
batch_size = 32

# Training Loop
for epoch in range(epochs):
    model.train()  # Set model to training mode
    for i in range(0, len(X_train), batch_size):
        X_batch = X_train[i:i+batch_size]
        y_batch = y_train[i:i+batch_size]
        
        X_batch_tensor = torch.tensor(X_batch, dtype=torch.float32)
        y_batch_tensor = torch.tensor(y_batch, dtype=torch.long)
        
        optimizer.zero_grad()  # Zero the gradients
        outputs = model(X_batch_tensor)
        loss = ce_loss(outputs, y_batch_tensor)  # Compute loss
        loss.backward()  # Backpropagation
        optimizer.step()  # Update weights
    
    print(f"Epoch [{epoch+1}/{epochs}], Loss: {loss.item():.4f}")

# Evaluation
model.eval()  # Set model to evaluation mode

with torch.no_grad():
    X_test_tensor = torch.tensor(X_test, dtype=torch.float32)  # Convert to tensor
    outputs = model(X_test_tensor)  # Forward pass
    _, pred = torch.max(outputs, 1)  # Get predicted labels

    tp_tn = (pred == y_test).sum().item()  # Calculate accuracy
    accuracy = tp_tn / len(y_test) * 100
    print(f"Test Accuracy: {accuracy:.2f}%")



