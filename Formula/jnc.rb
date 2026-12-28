class Jnc < Formula
  desc "Check, query, compare and transform JSON, with JSON Schema validation"
  homepage "https://thorfuchs.github.io/Swift-JSON/"
  # macOS: signed with a Developer ID and notarized by Apple. Linux is set below.
  url "https://github.com/ThorFuchs/Swift-JSON/releases/download/2.2.0/swift-json-2.2.0-macos-arm64.tar.gz"
  sha256 "ec0464ef13e65774484d1c8ed7946c7887951a22cf6b4f17ae0898176e414d46"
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
      url "https://github.com/ThorFuchs/Swift-JSON/releases/download/2.2.0/swift-json-2.2.0-linux-arm64.tar.gz"
      sha256 "c62c0b97200df9a8ac89870ba96ea38d9a7597a38910aa04a225888c18482e36"
    end
    on_intel do
      url "https://github.com/ThorFuchs/Swift-JSON/releases/download/2.2.0/swift-json-2.2.0-linux-x86_64.tar.gz"
      sha256 "0b1f36c6d5bb6195733b60b6ef65bfe79eb32ab8018905857892c6b85f187ade"
    end
  end

  def install
    # The program finds its JSON Schema files next to itself, so both stay together.
    libexec.install "bin"
    bin.install_symlink libexec/"bin/swift-json"
    bin.install_symlink libexec/"bin/swift-json" => "jnc"
    prefix.install "Licenses"

    # The released scripts complete `swift-json`. Register them for `jnc` as well.
    bash = "share/bash-completion/completions/swift-json"
    inreplace bash, "-F _swift_json swift-json", "-F _swift_json swift-json jnc"
    bash_completion.install bash
    bash_completion.install_symlink bash_completion/"swift-json" => "jnc"

    zsh = "share/zsh/site-functions/_swift-json"
    inreplace zsh, "#compdef swift-json", "#compdef swift-json jnc"
    zsh_completion.install zsh

    fish_completion.install "share/fish/vendor_completions.d/swift-json.fish"
    (buildpath/"jnc.fish").write "complete -c jnc -w swift-json\n"
    fish_completion.install "jnc.fish"
  end

  test do
    assert_match "swift-json #{version}", shell_output("#{bin}/jnc --version")
    assert_match version.to_s, shell_output("#{bin}/swift-json --version")

    (testpath/"value.json").write '{"name": "Ada"}'
    (testpath/"schema.json").write <<~JSON
      {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["name"],
        "properties": {"name": {"type": "string"}}
      }
    JSON
    assert_equal "\"Ada\"\n", shell_output("#{bin}/jnc query --compact .name value.json")
    # Validation needs the schema files next to the program.
    system bin/"jnc", "validate", "--schema", "schema.json", "value.json"
    (testpath/"invalid.json").write '{"name": 1}'
    shell_output("#{bin}/jnc validate --schema schema.json invalid.json", 1)
  end
end
