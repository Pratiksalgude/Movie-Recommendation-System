import os
import zipfile
from io import BytesIO
from urllib.request import urlopen
import csv

url = 'https://files.grouplens.org/datasets/movielens/ml-100k.zip'
print('Downloading MovieLens dataset...')
data = urlopen(url).read()

print('Extracting archive...')
with zipfile.ZipFile(BytesIO(data)) as z:
    lines = z.read('ml-100k/u.item').decode('latin-1').splitlines()

genres_list = [
    'unknown', 'Action', 'Adventure', 'Animation', "Children's", 'Comedy', 'Crime',
    'Documentary', 'Drama', 'Fantasy', 'Film-Noir', 'Horror', 'Musical', 'Mystery',
    'Romance', 'Sci-Fi', 'Thriller', 'War', 'Western'
]

rows = []
for line in lines:
    parts = line.split('|')
    if len(parts) < 2:
        continue

    title = parts[1]
    genre_names = [genres_list[i] for i, flag in enumerate(parts[5:]) if flag == '1']
    rows.append({'title': title, 'genres': '|'.join(genre_names)})

os.makedirs('data', exist_ok=True)
with open('data/movies.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['title', 'genres'])
    writer.writeheader()
    writer.writerows(rows)
print(f'Wrote {len(rows)} movies to data/movies.csv')
