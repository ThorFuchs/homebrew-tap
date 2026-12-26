class Lqc < Formula
  desc "Render, validate and inspect Shopify Liquid templates"
  homepage "https://thorfuchs.github.io/Swift-Liquid/"
  # macOS: signed with a Developer ID and notarized by Apple. Linux is set below.
  url "https://github.com/ThorFuchs/Swift-Liquid/releases/download/4.1.0/swift-liquid-4.1.0-macos-arm64.tar.gz"
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"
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
      url "https://github.com/ThorFuchs/Swift-Liquid/releases/download/4.1.0/swift-liquid-4.1.0-linux-arm64.tar.gz"
      sha256 "e8d480acb4662fe721d8ef12c40582b5f0a8fbbeda31e56b873d924065fec7f1"
    end
    on_intel do
      url "https://github.com/ThorFuchs/Swift-Liquid/releases/download/4.1.0/swift-liquid-4.1.0-linux-x86_64.tar.gz"
      sha256 "1510a5aacf20093e5a5bd5b63eeea3d76bf5667483305469cb2e9bb89010f5e9"
    end
  end

  def install
    bin.install "bin/liquid"
    bin.install_symlink "liquid" => "lqc"
    prefix.install "Licenses"
  end

  test do
    assert_equal "Swift-Liquid #{version}\n", shell_output("#{bin}/lqc --version")
    assert_equal "Swift-Liquid #{version}\n", shell_output("#{bin}/liquid --version")

    (testpath/"page.liquid").write "Hello, {{ name | upcase }}!"
    (testpath/"data.json").write '{"name": "Ada"}'
    assert_equal "Hello, ADA!", shell_output("#{bin}/lqc render page.liquid --data data.json")
    (testpath/"broken.liquid").write "{% if %}"
    shell_output("#{bin}/lqc validate broken.liquid 2>&1", 4)
  end
end
