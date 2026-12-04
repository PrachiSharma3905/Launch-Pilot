import { Suspense } from "react";
import ProjectDetailClient from "./ProjectDetailClient";
import { INITIAL_MOCK_PROJECTS } from "@/data/mockProjects";

export function generateStaticParams() {
  return INITIAL_MOCK_PROJECTS.map((project) => ({
    id: project.id,
  }));
}

interface ProjectPageProps {
  params: Promise<{ id: string }>;
}

export default async function ProjectPage({ params }: ProjectPageProps) {
  const { id } = await params;

  return (
    <Suspense
      fallback={
        <div className="flex flex-1 items-center justify-center p-20 text-slate-500 text-sm">
          Loading startup blueprint...
        </div>
      }
    >
      <ProjectDetailClient id={id} />
    </Suspense>
  );
}
