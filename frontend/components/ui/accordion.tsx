"use client"

import * as React from "react"
import { ChevronDown } from "lucide-react"
import { cn } from "@/lib/utils"

const Accordion = React.forwardRef<
    HTMLDivElement,
    React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
    <div ref={ref} className={cn("w-full", className)} {...props} />
))
Accordion.displayName = "Accordion"

const AccordionItem = React.forwardRef<
    HTMLDivElement,
    React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
    <div ref={ref} className={cn("border-b", className)} {...props} />
))
AccordionItem.displayName = "AccordionItem"

const AccordionTrigger = React.forwardRef<
    HTMLButtonElement,
    React.ButtonHTMLAttributes<HTMLButtonElement> & { isOpen?: boolean, onToggle?: () => void }
>(({ className, children, isOpen, onToggle, ...props }, ref) => (
    <div className="flex">
        <button
            ref={ref}
            onClick={onToggle}
            className={cn(
                "flex flex-1 items-center justify-between py-4 font-medium transition-all hover:underline [&[data-state=open]>svg]:rotate-180",
                className
            )}
            {...props}
        >
            {children}
            <ChevronDown className={`h-4 w-4 shrink-0 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} />
        </button>
    </div>
))
AccordionTrigger.displayName = "AccordionTrigger"

const AccordionContent = React.forwardRef<
    HTMLDivElement,
    React.HTMLAttributes<HTMLDivElement> & { isOpen?: boolean }
>(({ className, children, isOpen, ...props }, ref) => (
    <div
        ref={ref}
        className={cn(
            "overflow-hidden text-sm transition-all data-[state=closed]:animate-accordion-up data-[state=open]:animate-accordion-down",
            isOpen ? "block" : "hidden",
            className
        )}
        {...props}
    >
        <div className={cn("pb-4 pt-0", className)}>{children}</div>
    </div>
))
AccordionContent.displayName = "AccordionContent"

// Simple State Wrapper for usage
const SimpleAccordionItem = ({ title, children, defaultValue = false }: { title: React.ReactNode, children: React.ReactNode, defaultValue?: boolean }) => {
    const [isOpen, setIsOpen] = React.useState(defaultValue);
    return (
        <AccordionItem className="border-b border-gray-100 dark:border-zinc-800">
            <AccordionTrigger isOpen={isOpen} onToggle={() => setIsOpen(!isOpen)} className="text-lg font-semibold text-gray-800 dark:text-gray-200 hover:no-underline hover:text-purple-600">
                {title}
            </AccordionTrigger>
            <AccordionContent isOpen={isOpen}>
                <div className="text-gray-600 dark:text-gray-400 leading-relaxed font-light text-base">
                    {children}
                </div>
            </AccordionContent>
        </AccordionItem>
    );
};

export { Accordion, AccordionItem, AccordionTrigger, AccordionContent, SimpleAccordionItem }
