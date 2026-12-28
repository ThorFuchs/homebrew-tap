class Mtc < Formula
  desc "Check KaTeX formulas and render them as MathML, Typst, Word, SVG, PNG or PDF"
  homepage "https://thorfuchs.github.io/Swift-Math-Engine/"
  # macOS: signed with a Developer ID and notarized by Apple. Linux is set below.
  url "https://github.com/ThorFuchs/Swift-Math-Engine/releases/download/1.4.2/swift-math-1.4.2-macos-arm64.tar.gz"
  sha256 "ff37f6395ac849c3967d8c52f9a5800052f681fcab26f266f6f799cba57a004c"
  license "Apache-2.0"

  livecheck do
    url :stable
    strategy :github_latest
  end

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sequoia
  end

  on_linux do
    on_arm do
      url "https://github.com/ThorFuchs/Swift-Math-Engine/releases/download/1.4.2/swift-math-1.4.2-linux-arm64.tar.gz"
      sha256 "1ab6be2d4c96e89fab830ed87e970510b762b4c69e86457a0d131b1473126ac3"
    end
    on_intel do
      url "https://github.com/ThorFuchs/Swift-Math-Engine/releases/download/1.4.2/swift-math-1.4.2-linux-x86_64.tar.gz"
      sha256 "261afe86e38f0c3ae9752f398a49865d3e34bb5f742c440a26deaa889708170a"
    end
  end

  def install
    # The program finds its fonts and data next to itself, so they stay together.
    libexec.install "bin"
    bin.install_symlink libexec/"bin/swift-math"
    bin.install_symlink libexec/"bin/swift-math" => "mtc"
    # NOTICE names license files by their path in Sources.
    prefix.install "Licenses", "Sources"

    # Every script completes both names; bash and fish look it up by the name of the file.
    generate_completions_from_executable(bin/"mtc", "completions")
    bash_completion.install_symlink bash_completion/"mtc" => "swift-math"
    fish_completion.install_symlink fish_completion/"mtc.fish" => "swift-math.fish"
  end

  test do
    assert_match "swift-math #{version} ", shell_output("#{bin}/mtc --version")
    assert_match "swift-math #{version} ", shell_output("#{bin}/swift-math --version")

    (testpath/"formula.tex").write "\\frac{a}{b}\n"
    assert_equal "$ frac(a, b) $\n", shell_output("#{bin}/mtc render formula.tex --format typst --display")
    # Drawing needs the fonts next to the program.
    system bin/"mtc", "render", "formula.tex", "--format", "pdf", "--font", "katex", "-o", "formula.pdf"
    assert_equal "%PDF-", (testpath/"formula.pdf").binread(5)
    (testpath/"broken.tex").write "\\frac{a"
    shell_output("#{bin}/mtc check broken.tex 2>&1", 2)
  end
end
