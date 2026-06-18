using DocumentFormat.OpenXml.Packaging;
using SnowflakePptx.Core;
using SnowflakePptx.Schema;
using Xunit;

namespace SnowflakePptx.Tests;

public class ContentInjectionTests
{
    private static string GetTemplatePath()
    {
        var envPath = Environment.GetEnvironmentVariable("SNOWFLAKE_TEMPLATE_PATH");
        if (!string.IsNullOrEmpty(envPath) && File.Exists(envPath))
            return envPath;

        var dir = AppContext.BaseDirectory;
        for (int i = 0; i < 10; i++)
        {
            var candidate = Path.Combine(dir, "assets", "templates",
                "SNOWFLAKE TEMPLATE JANUARY 2026.pptx");
            if (File.Exists(candidate)) return candidate;

            candidate = Path.Combine(dir, "scripts", "snowflake", "templates",
                "SNOWFLAKE TEMPLATE JANUARY 2026.pptx");
            if (File.Exists(candidate)) return candidate;

            dir = Path.GetDirectoryName(dir) ?? dir;
        }

        var repoRoot = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory,
            "..", "..", "..", "..", ".."));
        return Path.Combine(repoRoot, "assets", "templates",
            "SNOWFLAKE TEMPLATE JANUARY 2026.pptx");
    }

    private static List<string> BuildAndExtractText(string yamlSnippet)
    {
        var templatePath = GetTemplatePath();
        if (!File.Exists(templatePath))
            return new List<string>(); // Skip gracefully

        var yaml = $"slides:\n{yamlSnippet}";
        var spec = SlideSpecDeserializer.Deserialize(yaml);
        var builder = new PresentationBuilder(templatePath);
        var result = builder.Build(spec);

        Assert.True(result.Success,
            $"Build failed: {string.Join("; ", result.Errors)}");
        Assert.NotNull(result.PptxBytes);

        var texts = new List<string>();
        using var ms = new MemoryStream(result.PptxBytes);
        using var doc = PresentationDocument.Open(ms, false);

        foreach (var slidePart in doc.PresentationPart!.SlideParts)
        {
            foreach (var shape in slidePart.Slide.Descendants()
                .Where(e => e.LocalName == "sp" || e.LocalName == "txBody"))
            {
                var runs = shape.Descendants()
                    .Where(e => e.LocalName == "t")
                    .Select(e => e.InnerText?.Trim() ?? "")
                    .Where(t => t.Length > 0);
                texts.AddRange(runs);
            }
        }

        return texts;
    }

    private static void AssertNoLoremIpsum(List<string> texts)
    {
        var allText = string.Join(" ", texts);
        Assert.DoesNotContain("Lorem ipsum", allText, StringComparison.OrdinalIgnoreCase);
        Assert.DoesNotContain("dolor sit amet", allText, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public void ThreeColumnIcons_InjectsAllFields()
    {
        var yaml = @"
  - type: three_column_icons
    title: ""Platform Capabilities Test""
    subtitle: ""Verifying injection""
    col1_icon: ""ai.svg""
    col1_title: ""AI Features""
    col1_content: ""Machine learning model registry with distributed training on dedicated compute pools.""
    col2_icon: ""analytics.svg""
    col2_title: ""Analytics""
    col2_content: ""Real-time analytics across all your data sources with automatic query optimization.""
    col3_icon: ""secure-data.svg""
    col3_title: ""Security""
    col3_content: ""Enterprise-grade security with role-based access control and dynamic data masking.""
    notes: ""Test notes for three column icons slide.""
";
        var texts = BuildAndExtractText(yaml);
        if (texts.Count == 0) return; // Template not found
        var allText = string.Join(" ", texts);

        Assert.Contains("Platform Capabilities Test", allText);
        Assert.Contains("AI Features", allText);
        Assert.Contains("Analytics", allText);
        Assert.Contains("Security", allText);
        Assert.Contains("Machine learning model registry", allText);
        Assert.Contains("Real-time analytics", allText);
        Assert.Contains("Enterprise-grade security", allText);
        AssertNoLoremIpsum(texts);
    }

    [Fact]
    public void FourColumnNumbers_InjectsAllFields()
    {
        var yaml = @"
  - type: four_column_numbers
    title: ""Key Metrics Test""
    subtitle: ""Verifying number injection""
    col1_number: ""5.6x""
    col1_content: ""Faster than managed Spark services in production workloads""
    col2_number: ""41%""
    col2_content: ""Average cost reduction from eliminating Spark infrastructure""
    col3_number: ""7 of 8""
    col3_content: ""Benchmarks won in independent TPC-H testing study""
    col4_number: ""5-33x""
    col4_content: ""Faster for SQL operations across diverse query patterns""
    notes: ""Test notes for four column numbers slide.""
";
        var texts = BuildAndExtractText(yaml);
        if (texts.Count == 0) return;
        var allText = string.Join(" ", texts);

        Assert.Contains("Key Metrics Test", allText);
        Assert.Contains("5.6x", allText);
        Assert.Contains("41%", allText);
        Assert.Contains("7 of 8", allText);
        Assert.Contains("5-33x", allText);
        Assert.Contains("Faster than managed Spark", allText);
        Assert.Contains("Average cost reduction", allText);
        AssertNoLoremIpsum(texts);
    }

    [Fact]
    public void FourColumnIcons_InjectsAllFields()
    {
        var yaml = @"
  - type: four_column_icons
    title: ""Capabilities Test""
    subtitle: ""Four pillars""
    col1_icon: ""ai.svg""
    col1_title: ""Snowpark ML""
    col1_content: ""Model registry, training on compute pools, monitoring and explainability.""
    col2_icon: ""process.svg""
    col2_title: ""Containers""
    col2_content: ""Run Docker on Snowflake GPU and CPU managed infrastructure clusters.""
    col3_icon: ""function.svg""
    col3_title: ""Native UDFs""
    col3_content: ""Python, Java, Scala UDFs executing in a secure sandbox environment.""
    col4_icon: ""iceberg-tables.svg""
    col4_title: ""Iceberg""
    col4_content: ""Native Iceberg read and write with linked catalog support enabled.""
    notes: ""Test notes.""
";
        var texts = BuildAndExtractText(yaml);
        if (texts.Count == 0) return;
        var allText = string.Join(" ", texts);

        Assert.Contains("Capabilities Test", allText);
        Assert.Contains("Snowpark ML", allText);
        Assert.Contains("Containers", allText);
        Assert.Contains("Native UDFs", allText);
        Assert.Contains("Iceberg", allText);
        Assert.Contains("Model registry", allText);
        AssertNoLoremIpsum(texts);
    }

    [Fact]
    public void TableStyled_InjectsTableContent()
    {
        var yaml = @"
  - type: table_styled
    title: ""Migration Results Test""
    subtitle: ""Enterprise customers""
    table:
      headers:
        - ""Customer""
        - ""Performance""
        - ""Savings""
      rows:
        - [""Acme Corp"", ""7x faster"", ""$4.5M/year""]
        - [""Beta Inc"", ""Met SLA"", ""54% reduction""]
    notes: ""Test notes.""
";
        var texts = BuildAndExtractText(yaml);
        if (texts.Count == 0) return;
        var allText = string.Join(" ", texts);

        Assert.Contains("Migration Results Test", allText);
        Assert.Contains("Acme Corp", allText);
        Assert.Contains("7x faster", allText);
        Assert.Contains("$4.5M/year", allText);
        AssertNoLoremIpsum(texts);
    }

    [Fact]
    public void Split_InjectsContentAndTitle()
    {
        var yaml = @"
  - type: split
    title: ""Connect for Spark""
    subtitle: ""Zero rewrites""
    content_title: ""Zero Code Changes""
    content: ""Snowpark Connect runs your existing Spark code on Snowflake engine. No clusters, no data movement.""
    image: ""photo_asset_product_build_female_developer_at.jpg""
    notes: ""Test notes.""
";
        var texts = BuildAndExtractText(yaml);
        if (texts.Count == 0) return;
        var allText = string.Join(" ", texts);

        Assert.Contains("Connect for Spark", allText);
        Assert.Contains("Zero Code Changes", allText);
        Assert.Contains("Snowpark Connect runs", allText);
        AssertNoLoremIpsum(texts);
    }

    [Fact]
    public void TwoColumnTitled_InjectsAllFields()
    {
        var yaml = @"
  - type: two_column_titled
    title: ""Migration Toolkit Test""
    subtitle: ""Two paths""
    col1_title: ""Snowpark Connect""
    col1_content: ""Run existing Spark code as-is on Snowflake. Swap your SparkSession for Snowpark Connect and deploy.""
    col2_title: ""Migration Accelerator""
    col2_content: ""Free tool that converts PySpark and Spark-Scala into native Snowpark code automatically.""
    notes: ""Test notes.""
";
        var texts = BuildAndExtractText(yaml);
        if (texts.Count == 0) return;
        var allText = string.Join(" ", texts);

        Assert.Contains("Migration Toolkit Test", allText);
        Assert.Contains("Snowpark Connect", allText);
        Assert.Contains("Migration Accelerator", allText);
        Assert.Contains("Run existing Spark code", allText);
        Assert.Contains("Free tool that converts", allText);
        AssertNoLoremIpsum(texts);
    }

    [Fact]
    public void NoLoremIpsum_SmokeTestSpec_AllSlides()
    {
        var templatePath = GetTemplatePath();
        if (!File.Exists(templatePath))
            return;

        var fixturePath = Path.Combine(AppContext.BaseDirectory, "fixtures", "smoke-test-spec.yaml");
        if (!File.Exists(fixturePath))
        {
            var sourceDir = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", ".."));
            fixturePath = Path.Combine(sourceDir, "fixtures", "smoke-test-spec.yaml");
        }
        Assert.True(File.Exists(fixturePath), $"Fixture not found: {fixturePath}");

        var yaml = File.ReadAllText(fixturePath);
        var spec = SlideSpecDeserializer.Deserialize(yaml);
        var builder = new PresentationBuilder(templatePath);
        var result = builder.Build(spec);

        Assert.True(result.Success, $"Build failed: {string.Join("; ", result.Errors)}");

        using var ms = new MemoryStream(result.PptxBytes!);
        using var doc = PresentationDocument.Open(ms, false);

        int slideIndex = 0;
        foreach (var slidePart in doc.PresentationPart!.SlideParts)
        {
            var slideTexts = slidePart.Slide.Descendants()
                .Where(e => e.LocalName == "t")
                .Select(e => e.InnerText?.Trim() ?? "")
                .Where(t => t.Length > 0)
                .ToList();

            var allText = string.Join(" ", slideTexts);

            if (allText.Contains("forward-looking statements", StringComparison.OrdinalIgnoreCase))
            {
                slideIndex++;
                continue;
            }

            Assert.False(
                allText.Contains("Lorem ipsum", StringComparison.OrdinalIgnoreCase),
                $"Slide {slideIndex + 1} contains 'Lorem ipsum' placeholder text");
            Assert.False(
                allText.Contains("dolor sit amet", StringComparison.OrdinalIgnoreCase),
                $"Slide {slideIndex + 1} contains 'dolor sit amet' placeholder text");

            slideIndex++;
        }
    }
}
