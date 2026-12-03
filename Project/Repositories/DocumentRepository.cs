using Microsoft.EntityFrameworkCore;
namespace LabMind;
public class DocumentRepository(LabDb db){
 public IQueryable<Document> Authorized(int userId)=>db.Documents.Where(d=>!d.Deleted&&(d.IsKnowledgeBase||d.OwnerId==userId));
 public IQueryable<DocumentChunk> AuthorizedChunks(int userId)=>db.DocumentChunks.Where(c=>!c.Document.Deleted&&c.Document.Status=="Ready"&&(c.Document.IsKnowledgeBase||c.Document.OwnerId==userId));
}
