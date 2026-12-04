class Author(models.Model):
    name = models.CharField(max_length=100)

class Book(models.Model):
    author = models.ForeignKey(Author, related_name='books', on_delete=models.CASCADE)
    rating = models.DecimalField(max_digits=3, decimal_places=1)
    is_published = models.BooleanField(default=False)

                  
Напишите ORM-запрос, который вернёт авторов с количеством опубликованных книг больше 5 и средней оценкой (rating) выше 7.5.

Author.objects.filter(Count(books__gte=5), filter(Q(books__rating__gte=7.5) & Q(books__is_published=True)))


SELECT name FROM Author au
JOIN Book b ON author = au.id
    WHERE COUNT(b.is_published) >= 5 AND b.rating >= 7.5;
    
    
Author.objects.filter(books__is_published=True)

 w = Author.objects.annotate(books_count=Count('books__is_published')).filter(books_count__gte=5)
 
  b = Author.objects.annotate(books_count=Count('books', filter=Q(books__is_published=True) & Q(books__rating__gte=7.5))).filter(books_count__gte=5)
  
  Author.objects.annotate(books_count=Count('books', filter=Q(books__is_published=True)), avg_rating=Avg('books__rating', filter=Q(books__is_published=True))).filter(books_count__gte=5, avg_rating__gte=7.5)
  

  Author.objects.annotate(
    published_count=Count('books', filter=Q(books__is_published=True)),
    avg_rating=Avg('books__rating')
).filter(
    published_count__gt=5,
    avg_rating__gt=7.5
)