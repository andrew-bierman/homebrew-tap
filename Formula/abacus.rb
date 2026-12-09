class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.3/abacus_0.21.3_darwin_arm64.tar.gz"
      sha256 "2c37386382aca74d2e2c8a574843324df2bacac733f7ef5cb9db211e7584d368"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.3/abacus_0.21.3_darwin_amd64.tar.gz"
      sha256 "0bda1d614f065d9ced79fa7f77f0db338b171d4e16def367366979638b7045a0"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.3/abacus_0.21.3_linux_arm64.tar.gz"
      sha256 "236320364df8931287d36f1a30a0fe9410dd1c6bc5699f6da08d68570044a8af"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.3/abacus_0.21.3_linux_amd64.tar.gz"
      sha256 "9a5a9a1d9997e0328b907e15f13df7c265d26c96cd3c0025d93c188d3ccf12bd"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
