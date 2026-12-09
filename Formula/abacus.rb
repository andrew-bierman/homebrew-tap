class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.2/abacus_0.21.2_darwin_arm64.tar.gz"
      sha256 "06a7c3b80510b33807d9186462326f6efdd5fb1bb089fbe1e8639f7350ed4211"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.2/abacus_0.21.2_darwin_amd64.tar.gz"
      sha256 "ca8eda32b592721ea0b64a12fa2ef7d327a427ec9016376b153673f7a61714b8"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.2/abacus_0.21.2_linux_arm64.tar.gz"
      sha256 "eb88bd9cc14fb9bf1e059f7874727bd3f0dffc4d18cc9ed3ca727c8c0014eb29"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.2/abacus_0.21.2_linux_amd64.tar.gz"
      sha256 "79817d4a5dda705adef33a49839bd7bdbc4338492d8da5a8f674fb7467f34710"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
