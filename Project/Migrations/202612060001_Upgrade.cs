using Microsoft.EntityFrameworkCore.Migrations;using Microsoft.EntityFrameworkCore.Infrastructure;
namespace LabMind.Migrations;
[DbContext(typeof(LabDb)),Migration("202612060001_Upgrade")]
public class Upgrade:Migration{
 protected override void Up(MigrationBuilder m){m.Sql("""
ALTER TABLE Users ADD FullName nvarchar(160) NOT NULL DEFAULT '', Email nvarchar(254) NOT NULL DEFAULT '', EmailConfirmed bit NOT NULL DEFAULT 0, Created datetime2 NULL, LastLogin datetime2 NULL, SecurityStamp nvarchar(100) NOT NULL DEFAULT '';
ALTER TABLE Documents ADD Active bit NOT NULL DEFAULT 1;
ALTER TABLE UserFeedback ADD Created datetime2 NULL, ReviewStatus nvarchar(30) NOT NULL DEFAULT 'Open';
ALTER TABLE UnansweredQuestions ADD ReviewStatus nvarchar(30) NOT NULL DEFAULT 'Open';
CREATE TABLE UserSessions (Id nvarchar(64) NOT NULL PRIMARY KEY,UserId int NOT NULL REFERENCES Users(Id),Created datetime2 NOT NULL,Expires datetime2 NOT NULL,LastSeen datetime2 NOT NULL,Revoked bit NOT NULL);
CREATE INDEX IX_UserSessions_UserId ON UserSessions(UserId);
CREATE TABLE RequestMetrics(Id int IDENTITY PRIMARY KEY,UserId int NOT NULL,Created datetime2 NOT NULL,Mode nvarchar(20) NOT NULL,Language nvarchar(10) NOT NULL,CategoryId int NULL,Answered bit NOT NULL,Failed bit NOT NULL,TotalMs float NOT NULL,FirstTokenMs float NOT NULL,GenerationMs float NOT NULL,RetrievalMs float NOT NULL,TokensPerSecond float NOT NULL,StagesJson nvarchar(max) NOT NULL);
CREATE INDEX IX_RequestMetrics_Created ON RequestMetrics(Created);
CREATE INDEX IX_Documents_Active_Status ON Documents(Active) INCLUDE(Status,IsKnowledgeBase,OwnerId,CategoryId,Deleted);
CREATE INDEX IX_ChatMessages_Role_Created ON ChatMessages(Created) INCLUDE(Role,Mode,Insufficient,ElapsedMs);
""");}
 protected override void Down(MigrationBuilder m){throw new NotSupportedException("Use the verified pre-upgrade SQL backup to revert without data loss.");}
}
