from django.db import models

class Note(models.Model):
    title = models.CharField(max_length=100)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)  # дата создания (когда событие попало в систему)
    
    class Meta:        
        # Параметр получения последней записи (для .latest() и .earliest())
        get_latest_by = 'created_at'
    
    def __str__(self):
        return self.title  # отображение в админке
    
    
class Author(models.Model):
    name = models.CharField(max_length=100)

class Book(models.Model):
    title = models.CharField(max_length=255, null=True, default="", verbose_name="Название книги")
    author = models.ForeignKey(Author, related_name='books', on_delete=models.CASCADE)
    rating = models.DecimalField(max_digits=3, decimal_places=1)
    is_published = models.BooleanField(default=False)
    
