using Microsoft.EntityFrameworkCore;using Microsoft.EntityFrameworkCore.Design;using Microsoft.Extensions.Configuration;
namespace LabMind;
public class DesignFactory:IDesignTimeDbContextFactory<LabDb>{public LabDb CreateDbContext(string[] args){var c=new ConfigurationBuilder().AddJsonFile(@"D:\LabMind\private.settings.json").Build();return new LabDb(new DbContextOptionsBuilder<LabDb>().UseSqlServer(c.GetConnectionString("LabMind")).Options);}}
