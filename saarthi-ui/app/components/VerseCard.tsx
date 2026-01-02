"use client";

import { motion } from "framer-motion";

interface VerseCardProps {
  verse: string;
}

export default function VerseCard({ verse }: VerseCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="mb-3 rounded-lg bg-[#FFF8E7] p-4 shadow-sm border border-[#D4AF37]/20"
    >
      <div className="flex items-start justify-between gap-3">
        <p className="text-sm italic text-gray-700 leading-relaxed flex-1">
          "{verse}"
        </p>
        <span className="text-xs font-medium text-[#D4AF37] bg-[#D4AF37]/10 px-2 py-1 rounded-full whitespace-nowrap">
          Gita Citation
        </span>
      </div>
    </motion.div>
  );
}

